from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from semantic_compiler.models import CompileResult, CPUResult, EnglishSource


def build_artifacts(
    *,
    manifest: dict[str, Any],
    semantic_ir: dict[str, Any],
    payload: dict[str, Any] | None,
    source: EnglishSource,
    prompt: str,
    cpu_result: CPUResult,
    raw_intent: str,
) -> dict[str, str]:
    """Render model output and harness evidence into an artifact package."""

    valid = payload is not None and cpu_result.valid
    artifacts = {
        "ir/semantic_ir.json": _json(semantic_ir),
        "human/brief.md": _payload_text(
            payload,
            "human_brief_markdown",
            _diagnostic_human_brief(manifest, cpu_result),
        ),
        "agent/context.md": _payload_text(
            payload,
            "agent_context_markdown",
            _diagnostic_agent_context(manifest, cpu_result),
        ),
        "agent/team.yaml": _yaml(semantic_ir.get("agent_team", [])),
        "agent/toolchain.yaml": _yaml(semantic_ir.get("toolchain", [])),
        "agent/build_graph.md": _build_graph_markdown(payload, semantic_ir),
        "ops/autonomy_policy.md": source.files.get("04_runtime_policy.md", "").strip() + "\n",
        "ops/release_loop.md": _release_policy_markdown(semantic_ir),
        "ops/runbook.md": _payload_text(payload, "ops_runbook_markdown", _diagnostic_runbook(manifest)),
        "adapters/openclaw.md": _payload_text(
            payload,
            "openclaw_adapter_markdown",
            source.files.get("07_openclaw_adapter.md", "").strip() + "\n",
        ),
        "web/website_blueprint.md": _payload_text(
            payload,
            "website_blueprint_markdown",
            "# Website Blueprint\n\nWaiting for a valid LLM CPU compile.\n",
        ),
        "evals/checklist.md": _payload_text(
            payload,
            "eval_checklist_markdown",
            _diagnostic_eval_checklist(),
        ),
        "source_intent.md": raw_intent.strip() + "\n",
        "source/semantic_source_manifest.json": _json(
            {
                "root": source.root,
                "source_digest": source.digest,
                "files": sorted(source.files),
            }
        ),
        "source/semantic_source.md": source.text,
        "prompt/compile_prompt.md": prompt,
        "model/raw_response.txt": cpu_result.raw_text,
        "model/parsed_response.json": _json(payload or {}),
        "model/validation.json": _json(
            {
                "valid": valid,
                "mode": cpu_result.mode,
                "model": cpu_result.model,
                "error": cpu_result.error,
                "validation_errors": cpu_result.validation_errors,
            }
        ),
        "next_actions.md": _next_actions_markdown(payload),
    }
    for name, content in source.files.items():
        artifacts[f"source/semantic_source/{name}"] = content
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


def _payload_text(payload: dict[str, Any] | None, key: str, fallback: str) -> str:
    if payload and isinstance(payload.get(key), str) and payload[key].strip():
        return payload[key].strip() + "\n"
    return fallback


def _diagnostic_human_brief(manifest: dict[str, Any], cpu_result: CPUResult) -> str:
    return f"""# Harness Diagnostic

The Semantic Compiler source is English, but no valid LLM CPU output was produced for this run.

- Compile digest: `{manifest["compile_digest"]}`
- Source digest: `{manifest["source_digest"]}`
- Intent digest: `{manifest["intent_digest"]}`
- CPU mode: `{cpu_result.mode}`
- Model: `{cpu_result.model or "unset"}`

The prompt and raw response were captured under `prompt/` and `model/`.
"""


def _diagnostic_agent_context(manifest: dict[str, Any], cpu_result: CPUResult) -> str:
    errors = "\n".join(f"- {error}" for error in cpu_result.validation_errors) or "- none"
    return f"""# Agent Context

This is a harness diagnostic package, not a completed semantic compile.

## What Is True

- English compiler source lives under `source/semantic_source/`.
- The LLM CPU did not return valid contract output.
- Compile digest: `{manifest["compile_digest"]}`

## Validation Errors

{errors}

## Next Safe Task

Inspect `prompt/compile_prompt.md` and `model/raw_response.txt`, then adjust the English source,
model configuration, or output validation contract.
"""


def _diagnostic_runbook(manifest: dict[str, Any]) -> str:
    return f"""# Runbook

## Configure Local LLM CPU

```bash
SEMANTIC_COMPILER_CPU=ollama SEMANTIC_COMPILER_MODEL=qwen3-coder:30b ./scripts/launch.sh
```

## Inspect This Run

```bash
cat prompt/compile_prompt.md
cat model/raw_response.txt
cat model/validation.json
```

## Current Compile Digest

`{manifest["compile_digest"]}`
"""


def _diagnostic_eval_checklist() -> str:
    return """# Evaluation Checklist

- [ ] English source files are present.
- [ ] Prompt artifact is present.
- [ ] Raw model response is present.
- [ ] `model/validation.json` reports `valid: true`.
- [ ] `ir/semantic_ir.json` uses `semantic-compiler.ir/v2`.
"""


def _build_graph_markdown(payload: dict[str, Any] | None, semantic_ir: dict[str, Any]) -> str:
    actions = payload.get("next_actions", []) if payload else []
    if actions:
        lines = ["# Build Graph", ""]
        for index, action in enumerate(actions, start=1):
            if isinstance(action, dict):
                title = action.get("title") or action.get("name") or f"Action {index}"
                detail = action.get("description") or action.get("task") or ""
            else:
                title = f"Action {index}"
                detail = str(action)
            lines.extend([f"## {index}. {title}", "", detail, ""])
        return "\n".join(lines)
    runtime_loop = semantic_ir.get("runtime_loop", "Waiting for valid model output.")
    return f"# Build Graph\n\n{runtime_loop}\n"


def _release_policy_markdown(semantic_ir: dict[str, Any]) -> str:
    policy = semantic_ir.get("release_policy")
    if isinstance(policy, list):
        body = "\n".join(f"- {item}" for item in policy)
    elif policy:
        body = str(policy)
    else:
        body = "Release requires valid model output, tests, artifact validation, and a clean diff."
    return f"# Release Loop\n\n{body}\n"


def _next_actions_markdown(payload: dict[str, Any] | None) -> str:
    actions = payload.get("next_actions", []) if payload else []
    lines = ["# Next Actions", ""]
    if not actions:
        lines.append("No valid model-generated next actions yet.")
        return "\n".join(lines) + "\n"
    for index, action in enumerate(actions, start=1):
        if isinstance(action, dict):
            title = action.get("title") or action.get("name") or f"Action {index}"
            detail = action.get("description") or action.get("task") or ""
        else:
            title = f"Action {index}"
            detail = str(action)
        lines.extend([f"## {index}. {title}", "", detail, ""])
    return "\n".join(lines)
