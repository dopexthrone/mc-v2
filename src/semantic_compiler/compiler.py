from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from semantic_compiler import __version__
from semantic_compiler.artifacts import build_artifacts
from semantic_compiler.english_source import load_english_source
from semantic_compiler.llm_cpu import config_from_env, invoke_cpu
from semantic_compiler.models import CompileInput, CompileResult, CPUConfig
from semantic_compiler.prompt import build_compile_prompt


class SemanticCompiler:
    """Harness for executing the English Semantic Compiler source on an LLM CPU."""

    def __init__(
        self,
        profile: str = "autonomous-safe",
        source_dir: str | Path = "semantic_source",
        cpu_config: CPUConfig | None = None,
    ) -> None:
        self.profile = profile
        self.source_dir = Path(source_dir)
        self.cpu_config = cpu_config or config_from_env()

    def planned_digest(self, raw_intent: str) -> str:
        """Return the digest for this source/intent/profile/model without invoking the CPU."""

        _, metadata = self._prepare(raw_intent, source_name="preflight")
        return str(metadata["compile_digest"])

    def compile(self, raw_intent: str, source_name: str = "inline") -> CompileResult:
        english_source, metadata = self._prepare(raw_intent, source_name)
        compile_input = CompileInput(
            raw_intent=raw_intent.strip(),
            source_name=source_name,
            profile=self.profile,
        )
        prompt = build_compile_prompt(
            source=english_source,
            raw_intent=compile_input.raw_intent,
            metadata=metadata,
        )
        cpu_result = invoke_cpu(self.cpu_config, prompt)
        payload = cpu_result.parsed if cpu_result.valid else None
        semantic_ir = _semantic_ir_from_payload(payload, metadata, cpu_result.validation_errors)

        manifest: dict[str, Any] = {
            "schema": "semantic-compiler.manifest/v2",
            **metadata,
            "valid_model_output": cpu_result.valid,
            "artifact_count": 0,
            "entrypoints": {
                "human": "human/brief.md",
                "agent": "agent/context.md",
                "machine": "ir/semantic_ir.json",
                "runbook": "ops/runbook.md",
                "prompt": "prompt/compile_prompt.md",
                "validation": "model/validation.json",
            },
        }
        artifacts = build_artifacts(
            manifest=manifest,
            semantic_ir=semantic_ir,
            payload=payload,
            source=english_source,
            prompt=prompt,
            cpu_result=cpu_result,
            raw_intent=compile_input.raw_intent,
        )
        manifest["artifact_count"] = len(artifacts) + 1
        artifacts["manifest.json"] = _stable_json(manifest)
        return CompileResult(
            manifest=manifest,
            semantic_ir=semantic_ir,
            artifacts=artifacts,
            payload=payload,
        )

    def _prepare(self, raw_intent: str, source_name: str) -> tuple[Any, dict[str, Any]]:
        compile_input = CompileInput(
            raw_intent=raw_intent.strip(),
            source_name=source_name,
            profile=self.profile,
        )
        english_source = load_english_source(self.source_dir)
        intent_digest = _digest(compile_input.raw_intent)
        generated_at = datetime.now(UTC).isoformat()
        compile_digest = _digest(
            "\n".join(
                [
                    english_source.digest,
                    intent_digest,
                    compile_input.profile,
                    self.cpu_config.identity,
                    __version__,
                ]
            )
        )
        metadata = {
            "compiler_version": __version__,
            "generated_at": generated_at,
            "source_name": compile_input.source_name,
            "source_digest": english_source.digest,
            "intent_digest": intent_digest,
            "compile_digest": compile_digest,
            "profile": compile_input.profile,
            "cpu_mode": self.cpu_config.mode,
            "model": self.cpu_config.model,
        }
        return english_source, metadata


def _semantic_ir_from_payload(
    payload: dict[str, Any] | None,
    metadata: dict[str, Any],
    validation_errors: list[str],
) -> dict[str, Any]:
    if payload and isinstance(payload.get("semantic_ir"), dict):
        semantic_ir = dict(payload["semantic_ir"])
        semantic_ir.setdefault("schema", "semantic-compiler.ir/v2")
        semantic_ir.update(
            {
                "compiler_version": metadata["compiler_version"],
                "generated_at": metadata["generated_at"],
                "source_name": metadata["source_name"],
                "source_digest": metadata["source_digest"],
                "intent_digest": metadata["intent_digest"],
                "compile_digest": metadata["compile_digest"],
            }
        )
        return semantic_ir
    return {
        "schema": "semantic-compiler.harness_diagnostic/v1",
        "compiler_version": metadata["compiler_version"],
        "generated_at": metadata["generated_at"],
        "source_name": metadata["source_name"],
        "source_digest": metadata["source_digest"],
        "intent_digest": metadata["intent_digest"],
        "compile_digest": metadata["compile_digest"],
        "title": "Semantic Compiler Harness Diagnostic",
        "mission": "Execute English compiler source on an LLM CPU and capture valid artifacts.",
        "compile_status": "invalid_model_output",
        "validation_errors": validation_errors,
        "agent_team": [],
        "toolchain": [],
        "runtime_loop": "Configure or repair the LLM CPU, then rerun the compile loop.",
    }


def _digest(text: str) -> str:
    return hashlib.sha256(text.strip().encode("utf-8")).hexdigest()[:16]


def _stable_json(data: Any) -> str:
    import json

    return json.dumps(data, indent=2, sort_keys=True) + "\n"
