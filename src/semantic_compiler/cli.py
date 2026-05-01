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
    compile_parser.add_argument("--json", action="store_true", help="Print manifest JSON.")
    compile_parser.set_defaults(func=_compile_command)

    tui_parser = subparsers.add_parser("tui", help="Open the human-facing terminal workbench.")
    tui_parser.add_argument("--out", default="builds/tui-session", help="Output directory.")
    tui_parser.add_argument("--profile", default="autonomous-safe", help="Autonomy profile.")
    tui_parser.set_defaults(func=_tui_command)

    loop_parser = subparsers.add_parser("run-loop", help="Compile changed intents repeatedly.")
    loop_parser.add_argument("--intents", default="intents", help="Directory containing .md intent files.")
    loop_parser.add_argument("--out", default="builds", help="Build output root.")
    loop_parser.add_argument("--state", default=".semantic-compiler/state.json", help="Loop state path.")
    loop_parser.add_argument("--interval", type=int, default=60, help="Seconds between scans.")
    loop_parser.add_argument("--profile", default="autonomous-safe", help="Autonomy profile.")
    loop_parser.add_argument("--once", action="store_true", help="Scan once and exit.")
    loop_parser.set_defaults(func=_run_loop_command)

    doctor_parser = subparsers.add_parser("doctor", help="Check local runtime dependencies.")
    doctor_parser.set_defaults(func=_doctor_command)

    args = parser.parse_args(argv)
    return int(args.func(args))


def _compile_command(args: argparse.Namespace) -> int:
    raw_intent, source_name = _read_intent(args.intent)
    compiler = SemanticCompiler(profile=args.profile)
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
        result = SemanticCompiler(profile=args.profile).compile(raw, source_name="tui")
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
        result = SemanticCompiler(profile=args.profile).compile(raw_intent, source_name="tui")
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
    compiler = SemanticCompiler(profile=args.profile)

    while True:
        changed = 0
        for intent_path in sorted(intents_dir.glob("*.md")):
            raw = intent_path.read_text(encoding="utf-8")
            result = compiler.compile(raw, source_name=str(intent_path))
            previous = state.get(str(intent_path))
            if previous == result.digest:
                continue
            destination = output_root / f"{intent_path.stem}-{result.digest}"
            write_artifacts(result, destination)
            state[str(intent_path)] = result.digest
            state[f"{str(intent_path)}:output"] = str(destination)
            changed += 1
        state["last_scan_unix"] = int(time.time())
        _write_state(state_path, state)
        print(f"scan complete: {changed} changed intent(s)", flush=True)
        if args.once:
            return 0
        time.sleep(max(args.interval, 1))


def _doctor_command(_: argparse.Namespace) -> int:
    checks = {
        "python": sys.version.split()[0],
        "git": _tool_version("git", ["git", "--version"]),
        "gh": _tool_version("gh", ["gh", "--version"]),
        "uv": _tool_version("uv", ["uv", "--version"]),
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
    return 0 if all(value != "missing" for value in checks.values()) else 1


def _read_intent(path: str | None) -> tuple[str, str]:
    if path:
        intent_path = Path(path)
        return intent_path.read_text(encoding="utf-8"), str(intent_path)
    return sys.stdin.read(), "stdin"


def _print_compile_summary(out: str, manifest: dict[str, object], written: list[Path]) -> None:
    if Console is None:
        print(f"Wrote {len(written)} artifacts to {out}")
        print(f"Digest: {manifest['intent_digest']}")
        return
    console = Console()
    console.print(
        Panel(
            f"Output: [bold]{out}[/bold]\n"
            f"Digest: [bold]{manifest['intent_digest']}[/bold]\n"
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
