from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from semantic_compiler.models import CompileResult


def build_artifacts(manifest: dict[str, Any], ir: dict[str, Any], raw_intent: str) -> dict[str, str]:
    artifacts = {
        "ir/semantic_ir.json": _json(ir),
        "human/brief.md": _human_brief(ir),
        "human/tui_storyboard.md": _tui_storyboard(ir),
        "agent/context.md": _agent_context(ir),
        "agent/team.yaml": _yaml(ir["agent_team"]),
        "agent/toolchain.yaml": _yaml(ir["toolchain"]),
        "agent/build_graph.md": _build_graph(ir),
        "ops/autonomy_policy.md": _autonomy_policy(ir),
        "ops/release_loop.md": _release_loop(ir),
        "ops/runbook.md": _runbook(ir),
        "adapters/openclaw.md": _openclaw_adapter(ir),
        "web/website_blueprint.md": _website_blueprint(ir),
        "evals/checklist.md": _eval_checklist(ir),
        "source_intent.md": raw_intent.strip() + "\n",
    }
    artifacts["manifest.json"] = _json(manifest)
    return artifacts


def write_artifacts(result: CompileResult, output_dir: Path) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for relative_path, content in result.artifacts.items():
        path = output_dir / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        written.append(path)
    return sorted(written)


def _json(data: Any) -> str:
    return json.dumps(data, indent=2, sort_keys=True) + "\n"


def _yaml(data: Any) -> str:
    return yaml.safe_dump(data, sort_keys=False)


def _human_brief(ir: dict[str, Any]) -> str:
    mission = ir["mission"]
    lines = [
        "# Semantic Compiler Brief",
        "",
        mission["one_sentence"],
        "",
        "## Success",
    ]
    lines.extend(f"- {item}" for item in mission["success_definition"])
    lines.extend(
        [
            "",
            "## First Principles",
        ]
    )
    lines.extend(f"- **{item['name']}**: {item['rule']}" for item in ir["first_principles"])
    lines.extend(
        [
            "",
            "## Current Shape",
            "",
            "The compiler is the stable core. Runtimes, websites, agent teams, and tools are "
            "adapters over the semantic IR.",
            "A human can start from a vague request; an agent can continue from `agent/context.md` "
            "and `ir/semantic_ir.json`.",
            "",
            "## Non-Negotiables",
        ]
    )
    lines.extend(f"- {item}" for item in ir["invariants"])
    lines.extend(["", "## Next Build Phases"])
    lines.extend(
        f"- {phase['phase']} {phase['name']}: {', '.join(phase['done_when'])}"
        for phase in ir["build_graph"]
    )
    return "\n".join(lines) + "\n"


def _agent_context(ir: dict[str, Any]) -> str:
    lines = [
        "# Agent Context Capsule",
        "",
        f"Intent digest: `{ir['intent_digest']}`",
        f"Compiler version: `{ir['compiler_version']}`",
        "",
        "## Mission",
        "",
        ir["mission"]["one_sentence"],
        "",
        "## Invariants",
    ]
    lines.extend(f"- {item}" for item in ir["invariants"])
    lines.extend(["", "## Interfaces"])
    lines.extend(
        f"- `{item['name']}`: {item['contract']} ({item['consumer']})"
        for item in ir["interfaces"]
    )
    lines.extend(["", "## Token Strategy"])
    lines.extend(f"- {item}" for item in ir["token_strategy"]["compression_rules"])
    lines.extend(["", "## Next Safe Task Protocol"])
    lines.extend(
        [
            "1. Read `manifest.json` and `ir/semantic_ir.json`.",
            "2. Pick one build graph phase or one failing evaluation.",
            "3. Edit the smallest owned file set.",
            "4. Run tests and update artifacts if contracts changed.",
            "5. Leave release notes or a rollback note for any behavior change.",
        ]
    )
    lines.extend(["", "## Known Risks"])
    lines.extend(f"- {item['risk']}: {item['mitigation']}" for item in ir["risk_register"])
    return "\n".join(lines) + "\n"


def _tui_storyboard(ir: dict[str, Any]) -> str:
    return f"""# TUI Storyboard

The terminal interface should feel like a command center for abstraction work, not a form.

## Flow

1. Open with the mission and current compiler profile.
2. Let the user paste rough intent or choose a file.
3. Show a five-level abstraction ladder from intent to self-compilation.
4. Compile and display the generated package path, digest, and next safe tasks.
5. Offer follow-on commands for `run-loop`, tests, and web workbench.

## Interaction Tone

- Fast, dense, and legible.
- Fun through motion, progress, and naming, not clutter.
- Honest about policy boundaries.

## Current Profile

`{ir["autonomy_policy"]["profile"]}`
"""


def _build_graph(ir: dict[str, Any]) -> str:
    lines = ["# Build Graph", ""]
    for phase in ir["build_graph"]:
        lines.extend(
            [
                f"## {phase['phase']} {phase['name']}",
                "",
                f"Depends on: {', '.join(phase['depends_on']) if phase['depends_on'] else 'none'}",
                "",
                "Done when:",
            ]
        )
        lines.extend(f"- {item}" for item in phase["done_when"])
        lines.append("")
    return "\n".join(lines)


def _autonomy_policy(ir: dict[str, Any]) -> str:
    policy = ir["autonomy_policy"]
    lines = [
        "# Autonomy Policy",
        "",
        f"Profile: `{policy['profile']}`",
        "",
        "This policy enables unattended local compilation while keeping high-impact actions explicit and auditable.",
        "",
        "## Allowed Without Prompt",
    ]
    lines.extend(f"- {item}" for item in policy["allowed_without_prompt"])
    lines.extend(["", "## Requires Policy Extension"])
    lines.extend(f"- {item}" for item in policy["requires_policy_extension"])
    lines.extend(["", "## Never Allowed"])
    lines.extend(f"- {item}" for item in policy["never_allowed"])
    lines.extend(["", "## Observability"])
    lines.extend(f"- {item}" for item in policy["observability"])
    return "\n".join(lines) + "\n"


def _release_loop(ir: dict[str, Any]) -> str:
    release = ir["release_loop"]
    lines = [
        "# Release Loop",
        "",
        f"Cadence: {release['cadence']}",
        "",
        "## Steps",
    ]
    lines.extend(f"{idx}. {step}" for idx, step in enumerate(release["steps"], start=1))
    lines.extend(["", "## State Files"])
    lines.extend(f"- `{path}`" for path in release["state_files"])
    return "\n".join(lines) + "\n"


def _runbook(ir: dict[str, Any]) -> str:
    return f"""# Runbook

## One-Time Setup

```bash
uv sync --extra dev
uv run semantic-compiler doctor
```

## Compile One Intent

```bash
uv run semantic-compiler compile examples/seed_intent.md --out builds/semantic-compiler-bootstrap
```

## Human TUI

```bash
uv run semantic-compiler tui
```

## Unattended Local Loop

```bash
mkdir -p intents builds
uv run semantic-compiler run-loop --intents intents --out builds --interval 60
```

## Agent Handoff

Give an agent these paths first:

- `manifest.json`
- `ir/semantic_ir.json`
- `agent/context.md`
- `agent/build_graph.md`
- `evals/checklist.md`

## Current Digest

`{ir["intent_digest"]}`
"""


def _openclaw_adapter(ir: dict[str, Any]) -> str:
    mapping = next(adapter for adapter in ir["adapters"] if adapter["name"] == "OpenClaw")["mapping"]
    lines = [
        "# OpenClaw Adapter Contract",
        "",
        "The semantic compiler should sit above OpenClaw as an intent-to-runtime compiler.",
        "OpenClaw receives concrete agents, tools, tasks, checks, and stop conditions rather than vague prose.",
        "",
        "## Mapping",
    ]
    lines.extend(f"- `{key}` -> {value}" for key, value in mapping.items())
    lines.extend(
        [
            "",
            "## Adapter Responsibilities",
            "",
            "- Read `ir/semantic_ir.json`.",
            "- Create or update OpenClaw project/task graph.",
            "- Register agents from `agent/team.yaml`.",
            "- Apply tool permissions from `agent/toolchain.yaml`.",
            "- Attach evaluations as runtime stop conditions.",
            "- Return run IDs and logs to the compiler state store.",
        ]
    )
    return "\n".join(lines) + "\n"


def _website_blueprint(ir: dict[str, Any]) -> str:
    return f"""# Website Blueprint

The website is a workbench, not a brochure. First screen: paste intent, compile preview, artifact graph.

## Core Views

- Intent editor with token-cost hints.
- Artifact graph showing human, agent, machine, ops, adapter, and eval outputs.
- Build phase rail from P0 to P6.
- Policy panel showing the active autonomy profile.
- Release panel showing tests, manifest digest, and promotion status.

## Initial Static Implementation

`web/index.html` implements a local browser preview of this workflow.

## Current Compiler Digest

`{ir["intent_digest"]}`
"""


def _eval_checklist(ir: dict[str, Any]) -> str:
    lines = [
        "# Evaluation Checklist",
        "",
        "A build is not promoted unless these checks pass.",
        "",
    ]
    for evaluation in ir["evaluations"]:
        lines.extend(
            [
                f"## {evaluation['id']}",
                "",
                f"Question: {evaluation['question']}",
                "",
                f"Check: `{evaluation['check']}`",
                "",
            ]
        )
    return "\n".join(lines)
