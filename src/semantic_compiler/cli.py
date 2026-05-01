from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

from semantic_compiler import __version__
from semantic_compiler.artifacts import write_artifacts
from semantic_compiler.compiler import SemanticCompiler
from semantic_compiler.english_source import load_english_source
from semantic_compiler.llm_cpu import config_from_env
from semantic_compiler.recursive import RecursiveConfig, expand_recursively, recursive_complete_key

try:
    from rich import box
    from rich.console import Console
    from rich.panel import Panel
    from rich.prompt import Prompt
    from rich.table import Table
except ImportError:  # pragma: no cover - exercised only in minimal environments.
    Console = None
    Panel = None
    Prompt = None
    Table = None
    box = None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="semantic-compiler",
        description="Compile vague agentic-system intent into executable artifacts.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    compile_parser = subparsers.add_parser("compile", help="Compile an intent file or stdin.")
    compile_parser.add_argument("intent", nargs="?", help="Path to intent markdown. Reads stdin if omitted.")
    compile_parser.add_argument("--out", default="builds/latest", help="Output directory.")
    compile_parser.add_argument("--profile", default="autonomous-safe", help="Autonomy profile.")
    _add_cpu_args(compile_parser)
    compile_parser.add_argument("--json", action="store_true", help="Print manifest JSON.")
    compile_parser.set_defaults(func=_compile_command)

    tui_parser = subparsers.add_parser("tui", help="Open the human-facing terminal workbench.")
    tui_parser.add_argument("--out", default="builds/tui-session", help="Output directory.")
    tui_parser.add_argument("--profile", default="autonomous-safe", help="Autonomy profile.")
    _add_cpu_args(tui_parser)
    tui_parser.set_defaults(func=_tui_command)

    loop_parser = subparsers.add_parser("run-loop", help="Compile changed intents repeatedly.")
    loop_parser.add_argument("--intents", default="intents", help="Directory containing .md intent files.")
    loop_parser.add_argument("--out", default="builds", help="Build output root.")
    loop_parser.add_argument("--state", default=".semantic-compiler/state.json", help="Loop state path.")
    loop_parser.add_argument("--interval", type=int, default=60, help="Seconds between scans.")
    loop_parser.add_argument("--profile", default="autonomous-safe", help="Autonomy profile.")
    _add_cpu_args(loop_parser)
    loop_parser.add_argument(
        "--recursive",
        action=argparse.BooleanOptionalAction,
        default=_env_bool("SEMANTIC_COMPILER_RECURSIVE", False),
        help="Compile model-generated next_actions into bounded child intents.",
    )
    loop_parser.add_argument(
        "--max-depth",
        type=int,
        default=int(_env("SEMANTIC_COMPILER_RECURSIVE_MAX_DEPTH", "2")),
        help="Maximum recursive child depth.",
    )
    loop_parser.add_argument(
        "--max-breadth",
        type=int,
        default=int(_env("SEMANTIC_COMPILER_RECURSIVE_MAX_BREADTH", "2")),
        help="Maximum next_actions compiled per parent.",
    )
    loop_parser.add_argument(
        "--max-recursive-compiles",
        type=int,
        default=int(_env("SEMANTIC_COMPILER_RECURSIVE_MAX_COMPILES", "2")),
        help="Maximum recursive child compiles per root per scan.",
    )
    loop_parser.add_argument(
        "--recursive-intents",
        default=_env("SEMANTIC_COMPILER_RECURSIVE_INTENTS", ".semantic-compiler/recursive_intents"),
        help="Directory for generated recursive child intents.",
    )
    loop_parser.add_argument("--once", action="store_true", help="Scan once and exit.")
    loop_parser.set_defaults(func=_run_loop_command)

    doctor_parser = subparsers.add_parser("doctor", help="Check local runtime dependencies.")
    doctor_parser.set_defaults(func=_doctor_command)

    args = parser.parse_args(argv)
    return int(args.func(args))


def _compile_command(args: argparse.Namespace) -> int:
    raw_intent, source_name = _read_intent(args.intent)
    compiler = _compiler_from_args(args)
    result = compiler.compile(raw_intent, source_name=source_name)
    written = write_artifacts(result, Path(args.out))
    if args.json:
        print(json.dumps(result.manifest, indent=2, sort_keys=True))
    else:
        _print_compile_summary(args.out, result.manifest, written)
    return 0


def _tui_command(args: argparse.Namespace) -> int:
    if Console is None:
        print("Rich is not installed; falling back to plain compile prompt.")
        raw = input("Paste intent: ")
        result = _compiler_from_args(args).compile(raw, source_name="tui")
        write_artifacts(result, Path(args.out))
        print(f"Wrote {args.out} ({result.digest})")
        return 0

    console = Console()
    console.clear()
    console.print(
        Panel(
            "[bold]Semantic Compiler[/bold]\n"
            "Compile intent into human, agent, machine, ops, adapter, and eval artifacts.",
            title="Intent Workbench",
            border_style="cyan",
            box=box.ROUNDED,
        )
    )
    console.print(_ladder_table())
    console.print(
        "\nPaste the intent. End with a blank line. Keep it rough; the compiler will lower entropy."
    )
    lines: list[str] = []
    while True:
        line = Prompt.ask("intent", default="")
        if line == "":
            break
        lines.append(line)
    raw_intent = "\n".join(lines).strip()
    if not raw_intent:
        console.print("[red]No intent supplied.[/red]")
        return 2

    with console.status("[cyan]Compiling semantic artifact package...[/cyan]"):
        result = _compiler_from_args(args).compile(raw_intent, source_name="tui")
        written = write_artifacts(result, Path(args.out))

    console.print(
        Panel(
            f"Digest: [bold]{result.digest}[/bold]\n"
            f"Artifacts: [bold]{len(written)}[/bold]\n"
            f"Output: [bold]{args.out}[/bold]\n\n"
            "Next: run tests, inspect agent/context.md, or start run-loop.",
            title="Compiled",
            border_style="green",
            box=box.ROUNDED,
        )
    )
    return 0


def _run_loop_command(args: argparse.Namespace) -> int:
    intents_dir = Path(args.intents)
    output_root = Path(args.out)
    state_path = Path(args.state)
    intents_dir.mkdir(parents=True, exist_ok=True)
    output_root.mkdir(parents=True, exist_ok=True)
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state = _load_state(state_path)
    compiler = _compiler_from_args(args)
    recursive_config = _recursive_config_from_args(args)

    while True:
        changed = 0
        compiled: list[str] = []
        recursive_reports: list[str] = []
        for intent_path in sorted(intents_dir.glob("*.md")):
            raw = intent_path.read_text(encoding="utf-8")
            planned_digest = compiler.planned_digest(raw)
            previous = state.get(str(intent_path))
            if previous == planned_digest:
                if recursive_config.enabled and not state.get(
                    recursive_complete_key(intent_path, planned_digest)
                ):
                    existing_output = state.get(f"{str(intent_path)}:output")
                    if isinstance(existing_output, str) and Path(existing_output).exists():
                        report = expand_recursively(
                            compiler=compiler,
                            root_intent_path=intent_path,
                            root_intent=raw,
                            root_digest=planned_digest,
                            root_output=Path(existing_output),
                            root_payload=None,
                            output_root=output_root,
                            state=state,
                            config=recursive_config,
                        )
                        recursive_reports.append(_recursive_report_line(intent_path.name, report))
                continue
            result = compiler.compile(raw, source_name=str(intent_path))
            destination = output_root / f"{intent_path.stem}-{result.digest}"
            write_artifacts(result, destination)
            state[str(intent_path)] = result.digest
            state[f"{str(intent_path)}:output"] = str(destination)
            state[f"{str(intent_path)}:valid"] = result.manifest["valid_model_output"]
            compiled.append(
                f"{intent_path.name}->{result.digest}:valid={result.manifest['valid_model_output']}"
            )
            if recursive_config.enabled:
                report = expand_recursively(
                    compiler=compiler,
                    root_intent_path=intent_path,
                    root_intent=raw,
                    root_digest=result.digest,
                    root_output=destination,
                    root_payload=result.payload,
                    output_root=output_root,
                    state=state,
                    config=recursive_config,
                )
                recursive_reports.append(_recursive_report_line(intent_path.name, report))
            changed += 1
        state["last_scan_unix"] = int(time.time())
        _write_state(state_path, state)
        detail = "; ".join(compiled) if compiled else "no changes"
        recursive_detail = "; ".join(recursive_reports) if recursive_reports else "recursive idle"
        print(
            f"scan complete: {changed} changed intent(s); {detail}; {recursive_detail}",
            flush=True,
        )
        if args.once:
            return 0
        time.sleep(max(args.interval, 1))


def _doctor_command(_: argparse.Namespace) -> int:
    cpu_config = config_from_env()
    try:
        source = load_english_source(Path("semantic_source"))
        source_status = f"{source.digest} ({len(source.files)} files)"
    except (OSError, ValueError) as exc:
        source_status = f"missing: {exc}"
    checks = {
        "python": sys.version.split()[0],
        "git": _tool_version("git", ["git", "--version"]),
        "gh": _tool_version("gh", ["gh", "--version"]),
        "uv": _tool_version("uv", ["uv", "--version"]),
        "english_source": source_status,
        "cpu": cpu_config.identity,
    }
    if Console is None:
        for name, version in checks.items():
            print(f"{name}: {version}")
    else:
        console = Console()
        table = Table(title="Semantic Compiler Doctor")
        table.add_column("Tool")
        table.add_column("Status")
        for name, version in checks.items():
            style = "green" if version != "missing" else "red"
            table.add_row(name, f"[{style}]{version}[/{style}]")
        console.print(table)
    return 0 if all(not value.startswith("missing") for value in checks.values()) else 1


def _add_cpu_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--source", default="semantic_source", help="English compiler source directory.")
    parser.add_argument("--cpu", choices=["diagnostic", "ollama", "command"], help="LLM CPU adapter.")
    parser.add_argument("--model", help="Model name for the CPU adapter, for example qwen3-coder:30b.")
    parser.add_argument("--model-command", help="Shell command that reads prompt on stdin and prints JSON.")
    parser.add_argument("--timeout", type=int, help="Model invocation timeout in seconds.")


def _compiler_from_args(args: argparse.Namespace) -> SemanticCompiler:
    return SemanticCompiler(
        profile=args.profile,
        source_dir=args.source,
        cpu_config=config_from_env(
            mode=args.cpu,
            model=args.model,
            command=args.model_command,
            timeout_seconds=args.timeout,
        ),
    )


def _recursive_config_from_args(args: argparse.Namespace) -> RecursiveConfig:
    return RecursiveConfig(
        enabled=bool(args.recursive),
        max_depth=max(args.max_depth, 0),
        max_breadth=max(args.max_breadth, 0),
        max_compiles_per_scan=max(args.max_recursive_compiles, 0),
        intent_root=Path(args.recursive_intents),
    )


def _recursive_report_line(root_name: str, report: object) -> str:
    compiled = len(getattr(report, "compiled", []))
    skipped = len(getattr(report, "skipped", []))
    deferred = len(getattr(report, "deferred", []))
    invalid = len(getattr(report, "invalid", []))
    complete = getattr(report, "complete", False)
    return (
        f"{root_name}:recursive compiled={compiled},skipped={skipped},"
        f"deferred={deferred},invalid={invalid},complete={complete}"
    )


def _read_intent(path: str | None) -> tuple[str, str]:
    if path:
        intent_path = Path(path)
        return intent_path.read_text(encoding="utf-8"), str(intent_path)
    return sys.stdin.read(), "stdin"


def _print_compile_summary(out: str, manifest: dict[str, object], written: list[Path]) -> None:
    if Console is None:
        print(f"Wrote {len(written)} artifacts to {out}")
        print(f"Compile digest: {manifest['compile_digest']}")
        print(f"Valid model output: {manifest['valid_model_output']}")
        return
    console = Console()
    console.print(
        Panel(
            f"Output: [bold]{out}[/bold]\n"
            f"Compile digest: [bold]{manifest['compile_digest']}[/bold]\n"
            f"Source digest: [bold]{manifest['source_digest']}[/bold]\n"
            f"Valid model output: [bold]{manifest['valid_model_output']}[/bold]\n"
            f"Artifacts: [bold]{len(written)}[/bold]\n"
            f"Agent entrypoint: [bold]{manifest['entrypoints']['agent']}[/bold]",
            title="Semantic Compile Complete",
            border_style="green",
            box=box.ROUNDED,
        )
    )


def _ladder_table() -> Table:
    table = Table(title="Abstraction Ladder", box=box.SIMPLE_HEAVY)
    table.add_column("Level", justify="right")
    table.add_column("Name")
    table.add_column("Output")
    rows = [
        ("0", "Intent", "rough request"),
        ("1", "Semantic IR", "typed system truth"),
        ("2", "Build Graph", "ordered work"),
        ("3", "Runtime Contracts", "policy and tools"),
        ("4", "Self-Compilation", "next compiler tasks"),
    ]
    for row in rows:
        table.add_row(*row)
    return table


def _tool_version(binary: str, command: list[str]) -> str:
    if shutil.which(binary) is None:
        return "missing"
    try:
        completed = subprocess.run(command, check=True, text=True, capture_output=True)
    except (OSError, subprocess.CalledProcessError):
        return "missing"
    return completed.stdout.splitlines()[0]


def _load_state(path: Path) -> dict[str, object]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _write_state(path: Path, state: dict[str, object]) -> None:
    path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _env(name: str, default: str) -> str:
    import os

    return os.getenv(name, default)


def _env_bool(name: str, default: bool) -> bool:
    value = _env(name, "1" if default else "0").strip().lower()
    return value in {"1", "true", "yes", "on"}
