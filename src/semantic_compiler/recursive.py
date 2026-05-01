from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from semantic_compiler.artifacts import write_artifacts
from semantic_compiler.compiler import SemanticCompiler
from semantic_compiler.llm_cpu import parse_model_json


@dataclass(frozen=True)
class RecursiveConfig:
    enabled: bool = False
    max_depth: int = 2
    max_breadth: int = 2
    max_compiles_per_scan: int = 2
    intent_root: Path = Path(".semantic-compiler/recursive_intents")


@dataclass
class RecursiveReport:
    root: str
    root_digest: str
    compiled: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    deferred: list[str] = field(default_factory=list)
    invalid: list[str] = field(default_factory=list)

    @property
    def complete(self) -> bool:
        return not self.deferred


def expand_recursively(
    *,
    compiler: SemanticCompiler,
    root_intent_path: Path,
    root_intent: str,
    root_digest: str,
    root_output: Path,
    root_payload: dict[str, Any] | None,
    output_root: Path,
    state: dict[str, Any],
    config: RecursiveConfig,
) -> RecursiveReport:
    """Compile next_actions into bounded child intents breadth-first."""

    report = RecursiveReport(root=str(root_intent_path), root_digest=root_digest)
    if not config.enabled or config.max_depth < 1 or config.max_breadth < 1:
        return report

    payload = root_payload or load_payload_from_output(root_output)
    if not payload:
        report.invalid.append(f"{root_intent_path}:no-valid-root-payload")
        return report

    compiled_this_scan = 0
    queue: list[tuple[int, str, str, str, dict[str, Any]]] = [
        (1, root_digest, str(root_intent_path), root_intent, payload)
    ]
    root_key = recursive_complete_key(root_intent_path, root_digest)

    while queue:
        depth, parent_digest, parent_label, parent_intent, parent_payload = queue.pop(0)
        if depth > config.max_depth:
            continue

        actions = _actions(parent_payload)[: config.max_breadth]
        for breadth_index, action in enumerate(actions, start=1):
            child_intent = _child_intent(
                root_intent_path=root_intent_path,
                parent_label=parent_label,
                parent_digest=parent_digest,
                parent_intent=parent_intent,
                depth=depth,
                breadth_index=breadth_index,
                max_depth=config.max_depth,
                action=action,
            )
            child_action_digest = _digest(child_intent)
            child_key = (
                f"recursive:{root_intent_path}:{root_digest}:"
                f"parent:{parent_digest}:d{depth}:b{breadth_index}:{child_action_digest}"
            )
            planned_digest = compiler.planned_digest(child_intent)
            child_output = (
                output_root
                / "recursive"
                / _slug(root_intent_path.stem)
                / f"d{depth}-b{breadth_index}-{_slug(_action_title(action))}-{planned_digest}"
            )
            child_intent_path = (
                config.intent_root
                / _slug(root_intent_path.stem)
                / f"d{depth}-b{breadth_index}-{_slug(_action_title(action))}-{child_action_digest}.md"
            )

            previous = state.get(child_key)
            if previous == planned_digest and (child_output / "manifest.json").exists():
                child_payload = load_payload_from_output(child_output)
                report.skipped.append(f"d{depth}/b{breadth_index}:{planned_digest}")
                if child_payload and depth < config.max_depth:
                    queue.append(
                        (
                            depth + 1,
                            planned_digest,
                            str(child_intent_path),
                            child_intent,
                            child_payload,
                        )
                    )
                continue

            if compiled_this_scan >= config.max_compiles_per_scan:
                report.deferred.append(f"d{depth}/b{breadth_index}:{planned_digest}")
                continue

            child_intent_path.parent.mkdir(parents=True, exist_ok=True)
            child_intent_path.write_text(child_intent, encoding="utf-8")
            result = compiler.compile(child_intent, source_name=str(child_intent_path))
            write_artifacts(result, child_output)
            state[child_key] = result.digest
            state[f"{child_key}:output"] = str(child_output)
            state[f"{child_key}:intent"] = str(child_intent_path)
            state[f"{child_key}:valid"] = result.manifest["valid_model_output"]
            state[f"{child_key}:depth"] = depth
            state[f"{child_key}:breadth"] = breadth_index
            compiled_this_scan += 1
            report.compiled.append(
                f"d{depth}/b{breadth_index}:{result.digest}:valid={result.manifest['valid_model_output']}"
            )

            if result.payload and depth < config.max_depth:
                queue.append((depth + 1, result.digest, str(child_intent_path), child_intent, result.payload))
            elif not result.manifest["valid_model_output"]:
                report.invalid.append(f"d{depth}/b{breadth_index}:{result.digest}")

    state[root_key] = report.complete
    state[f"{root_key}:updated_unix"] = int(time.time())
    _write_report(root_output, report)
    return report


def load_payload_from_output(output_dir: Path) -> dict[str, Any] | None:
    parsed_path = output_dir / "model" / "parsed_response.json"
    if parsed_path.exists():
        try:
            parsed = json.loads(parsed_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            parsed = None
        if isinstance(parsed, dict) and parsed:
            return parsed

    raw_path = output_dir / "model" / "raw_response.txt"
    if not raw_path.exists():
        return None
    parsed, errors = parse_model_json(raw_path.read_text(encoding="utf-8"))
    if errors:
        return None
    return parsed


def _actions(payload: dict[str, Any]) -> list[Any]:
    actions = payload.get("next_actions", [])
    if not isinstance(actions, list):
        return []
    return actions


def _child_intent(
    *,
    root_intent_path: Path,
    parent_label: str,
    parent_digest: str,
    parent_intent: str,
    depth: int,
    breadth_index: int,
    max_depth: int,
    action: Any,
) -> str:
    action_json = json.dumps(action, indent=2, sort_keys=True)
    return f"""# Recursive Self-Compile Intent

Root intent: `{root_intent_path}`
Parent: `{parent_label}`
Parent digest: `{parent_digest}`
Depth: `{depth}` of `{max_depth}`
Breadth index: `{breadth_index}`

## Action To Compile

```json
{action_json}
```

## Parent Intent Context

{parent_intent.strip()}

## Compile Direction

Compile the action above into the next concrete semantic compiler improvement for this Ubuntu
agent-systems compiler. Preserve the architecture:

- English source is the compiler.
- The LLM is the CPU.
- Python remains the deterministic harness.
- Recursive work must stay digest-addressed and inspectable.
- Child outputs may propose deeper `next_actions`, but each action must be bounded enough for a
  Codex or local coding model to implement with tests and rollback notes.

Return the exact JSON contract required by `semantic_source/02_compile_contract.md`.
"""


def _write_report(root_output: Path, report: RecursiveReport) -> None:
    path = root_output / "recursive" / "summary.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {
                "root": report.root,
                "root_digest": report.root_digest,
                "complete": report.complete,
                "compiled": report.compiled,
                "skipped": report.skipped,
                "deferred": report.deferred,
                "invalid": report.invalid,
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )


def recursive_complete_key(root_intent_path: Path, root_digest: str) -> str:
    return f"recursive:{root_intent_path}:{root_digest}:complete"


def _action_title(action: Any) -> str:
    if isinstance(action, dict):
        return str(action.get("title") or action.get("name") or action.get("task") or "action")
    return str(action)[:80] or "action"


def _digest(text: str) -> str:
    return hashlib.sha256(text.strip().encode("utf-8")).hexdigest()[:16]


def _slug(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return slug[:80] or "item"
