from __future__ import annotations

import json

from semantic_compiler.artifacts import write_artifacts
from semantic_compiler.compiler import SemanticCompiler

SEED_INTENT = """
Build a semantic compiler for agentic systems from vague request.
It needs human and agent usable outputs, a TUI, token efficiency,
OpenClaw adapter potential, autonomous compile loop, and release discipline.
"""


def test_compile_generates_human_agent_machine_and_ops_artifacts(tmp_path):
    result = SemanticCompiler().compile(SEED_INTENT, source_name="test")
    written = write_artifacts(result, tmp_path)
    relative = {path.relative_to(tmp_path).as_posix() for path in written}

    assert "manifest.json" in relative
    assert "ir/semantic_ir.json" in relative
    assert "human/brief.md" in relative
    assert "agent/context.md" in relative
    assert "ops/autonomy_policy.md" in relative
    assert "adapters/openclaw.md" in relative
    assert "evals/checklist.md" in relative


def test_manifest_is_stable_and_points_to_entrypoints():
    first = SemanticCompiler().compile(SEED_INTENT, source_name="test")
    second = SemanticCompiler().compile(SEED_INTENT, source_name="test")

    assert first.digest == second.digest
    assert first.manifest["entrypoints"]["agent"] == "agent/context.md"
    assert first.manifest["artifact_count"] == len(first.artifacts)


def test_semantic_ir_contains_token_strategy_and_release_loop():
    result = SemanticCompiler().compile(SEED_INTENT, source_name="test")
    ir = json.loads(result.artifacts["ir/semantic_ir.json"])

    assert ir["token_strategy"]["goal"].startswith("Maximize")
    assert "continuous local compile" in ir["release_loop"]["cadence"]
    assert any(capability["id"] == "runtime.loop" for capability in ir["capabilities"])
