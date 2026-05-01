from __future__ import annotations

import json
import os
import re
import subprocess
import urllib.error
import urllib.request
from typing import Any

from semantic_compiler.models import CPUConfig, CPUResult

REQUIRED_TOP_LEVEL_KEYS = {
    "semantic_ir",
    "human_brief_markdown",
    "agent_context_markdown",
    "ops_runbook_markdown",
    "eval_checklist_markdown",
    "openclaw_adapter_markdown",
    "website_blueprint_markdown",
    "next_actions",
}


def config_from_env(
    *,
    mode: str | None = None,
    model: str | None = None,
    command: str | None = None,
    timeout_seconds: int | None = None,
) -> CPUConfig:
    resolved_mode = mode or os.getenv("SEMANTIC_COMPILER_CPU") or "diagnostic"
    resolved_model = model or os.getenv("SEMANTIC_COMPILER_MODEL")
    resolved_command = command or os.getenv("SEMANTIC_COMPILER_MODEL_COMMAND")
    resolved_timeout = timeout_seconds or int(os.getenv("SEMANTIC_COMPILER_TIMEOUT", "900"))
    if resolved_model and resolved_mode == "diagnostic":
        resolved_mode = "ollama"
    return CPUConfig(
        mode=resolved_mode,
        model=resolved_model,
        command=resolved_command,
        timeout_seconds=resolved_timeout,
    )


def invoke_cpu(config: CPUConfig, prompt: str) -> CPUResult:
    if config.mode == "diagnostic":
        return _diagnostic_result(config, prompt)
    if config.mode == "ollama":
        return _ollama_result(config, prompt)
    if config.mode == "command":
        return _command_result(config, prompt)
    return CPUResult(
        mode=config.mode,
        model=config.model,
        raw_text="",
        error=f"unsupported CPU mode: {config.mode}",
        validation_errors=[f"unsupported CPU mode: {config.mode}"],
    )


def validate_payload(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    missing = sorted(REQUIRED_TOP_LEVEL_KEYS.difference(payload))
    if missing:
        errors.append(f"missing top-level keys: {', '.join(missing)}")
    if not isinstance(payload.get("semantic_ir"), dict):
        errors.append("semantic_ir must be an object")
    if not isinstance(payload.get("next_actions", []), list):
        errors.append("next_actions must be a list")
    for key in REQUIRED_TOP_LEVEL_KEYS - {"semantic_ir", "next_actions"}:
        if key in payload and not isinstance(payload[key], str):
            errors.append(f"{key} must be a string")
    return errors


def parse_model_json(raw_text: str) -> tuple[dict[str, Any] | None, list[str]]:
    candidates = [raw_text.strip()]
    fenced = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", raw_text, flags=re.DOTALL)
    candidates.extend(candidate.strip() for candidate in fenced)
    object_match = re.search(r"\{.*\}", raw_text, flags=re.DOTALL)
    if object_match:
        candidates.append(object_match.group(0))

    parse_errors: list[str] = []
    for candidate in candidates:
        if not candidate:
            continue
        try:
            parsed = json.loads(candidate)
        except json.JSONDecodeError as exc:
            parse_errors.append(f"json parse failed: {exc}")
            continue
        if not isinstance(parsed, dict):
            return None, ["model JSON root must be an object"]
        validation_errors = validate_payload(parsed)
        if validation_errors:
            return parsed, validation_errors
        return parsed, []
    return None, parse_errors[-3:] or ["model returned no JSON object"]


def _diagnostic_result(config: CPUConfig, prompt: str) -> CPUResult:
    raw = (
        "No LLM CPU was configured. The harness captured the prompt that would have been executed.\n\n"
        f"Prompt bytes: {len(prompt.encode('utf-8'))}\n"
    )
    return CPUResult(
        mode=config.mode,
        model=config.model,
        raw_text=raw,
        error="no LLM CPU configured",
        validation_errors=["configure SEMANTIC_COMPILER_CPU=ollama and SEMANTIC_COMPILER_MODEL"],
    )


def _ollama_result(config: CPUConfig, prompt: str) -> CPUResult:
    if not config.model:
        return CPUResult(
            mode=config.mode,
            model=config.model,
            raw_text="",
            error="ollama CPU requires a model",
            validation_errors=["SEMANTIC_COMPILER_MODEL is required for ollama CPU"],
        )
    endpoint = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
    request = urllib.request.Request(
        f"{endpoint}/api/chat",
        data=json.dumps(
            {
                "model": config.model,
                "stream": False,
                "messages": [
                    {
                        "role": "system",
                        "content": "You execute natural-language compiler source and return strict JSON.",
                    },
                    {"role": "user", "content": prompt},
                ],
                "options": {"temperature": 0.1},
            }
        ).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=config.timeout_seconds) as response:
            body = json.loads(response.read().decode("utf-8"))
    except (OSError, TimeoutError, urllib.error.URLError, json.JSONDecodeError) as exc:
        return CPUResult(
            mode=config.mode,
            model=config.model,
            raw_text="",
            error=f"ollama invocation failed: {exc}",
            validation_errors=[f"ollama invocation failed: {exc}"],
        )

    raw_text = str(body.get("message", {}).get("content", ""))
    parsed, errors = parse_model_json(raw_text)
    return CPUResult(
        mode=config.mode,
        model=config.model,
        raw_text=raw_text,
        parsed=parsed,
        validation_errors=errors,
    )


def _command_result(config: CPUConfig, prompt: str) -> CPUResult:
    if not config.command:
        return CPUResult(
            mode=config.mode,
            model=config.model,
            raw_text="",
            error="command CPU requires SEMANTIC_COMPILER_MODEL_COMMAND",
            validation_errors=["SEMANTIC_COMPILER_MODEL_COMMAND is required for command CPU"],
        )
    try:
        completed = subprocess.run(
            config.command,
            input=prompt,
            shell=True,
            check=False,
            capture_output=True,
            text=True,
            timeout=config.timeout_seconds,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return CPUResult(
            mode=config.mode,
            model=config.model,
            raw_text="",
            error=f"command CPU failed: {exc}",
            validation_errors=[f"command CPU failed: {exc}"],
        )
    raw_text = completed.stdout
    if completed.returncode != 0:
        return CPUResult(
            mode=config.mode,
            model=config.model,
            raw_text=raw_text + completed.stderr,
            error=f"command CPU exited with {completed.returncode}",
            validation_errors=[f"command CPU exited with {completed.returncode}"],
        )
    parsed, errors = parse_model_json(raw_text)
    return CPUResult(
        mode=config.mode,
        model=config.model,
        raw_text=raw_text,
        parsed=parsed,
        validation_errors=errors,
    )
