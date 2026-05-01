from __future__ import annotations

import json
import sys
from pathlib import Path

from semantic_compiler.artifacts import write_artifacts
from semantic_compiler.compiler import SemanticCompiler
from semantic_compiler.english_source import load_english_source
from semantic_compiler.models import CPUConfig
from semantic_compiler.recursive import RecursiveConfig, expand_recursively, recursive_complete_key

SEED_INTENT = """
Build a semantic compiler for agentic systems from vague request.
It needs human and agent usable outputs, a TUI, token efficiency,
OpenClaw adapter potential, autonomous compile loop, and release discipline.
"""


def test_english_source_is_the_compiler_source():
    source = load_english_source(Path("semantic_source"))

    assert "00_identity.md" in source.files
    assert "The source language is natural English" in source.files["00_identity.md"]
    assert "The LLM is the execution substrate" in source.files["01_first_principles.md"]
    assert len(source.digest) == 16


def test_diagnostic_compile_generates_harness_artifacts(tmp_path):
    compiler = SemanticCompiler(cpu_config=CPUConfig(mode="diagnostic"))
    result = compiler.compile(SEED_INTENT, source_name="test")
    written = write_artifacts(result, tmp_path)
    relative = {path.relative_to(tmp_path).as_posix() for path in written}

    assert result.manifest["valid_model_output"] is False
    assert "prompt/compile_prompt.md" in relative
    assert "model/raw_response.txt" in relative
    assert "model/parsed_response.json" in relative
    assert "model/validation.json" in relative
    assert "source/semantic_source/00_identity.md" in relative
    assert result.semantic_ir["schema"] == "semantic-compiler.harness_diagnostic/v1"


def test_command_cpu_compile_generates_v2_ir(tmp_path):
    command = f"{sys.executable} tests/fixtures/mock_model_cpu.py"
    compiler = SemanticCompiler(cpu_config=CPUConfig(mode="command", command=command))
    result = compiler.compile(SEED_INTENT, source_name="test")
    written = write_artifacts(result, tmp_path)
    relative = {path.relative_to(tmp_path).as_posix() for path in written}
    ir = json.loads((tmp_path / "ir/semantic_ir.json").read_text(encoding="utf-8"))

    assert result.manifest["valid_model_output"] is True
    assert result.manifest["artifact_count"] == len(result.artifacts)
    assert "human/brief.md" in relative
    assert "agent/context.md" in relative
    assert "ops/autonomy_policy.md" in relative
    assert "adapters/openclaw.md" in relative
    assert "evals/checklist.md" in relative
    assert ir["schema"] == "semantic-compiler.ir/v2"
    assert ir["source_digest"] == result.manifest["source_digest"]


def test_compile_digest_includes_english_source(tmp_path):
    source_copy = tmp_path / "semantic_source"
    source_copy.mkdir()
    for path in Path("semantic_source").glob("*.md"):
        (source_copy / path.name).write_text(path.read_text(encoding="utf-8"), encoding="utf-8")

    compiler = SemanticCompiler(source_dir=source_copy, cpu_config=CPUConfig(mode="diagnostic"))
    first = compiler.compile(SEED_INTENT, source_name="test")
    identity = source_copy / "00_identity.md"
    identity.write_text(identity.read_text(encoding="utf-8") + "\nNew semantic line.\n", encoding="utf-8")
    second = compiler.compile(SEED_INTENT, source_name="test")

    assert first.manifest["intent_digest"] == second.manifest["intent_digest"]
    assert first.manifest["source_digest"] != second.manifest["source_digest"]
    assert first.digest != second.digest


def test_recursive_expansion_compiles_child_intents(tmp_path):
    command = f"{sys.executable} tests/fixtures/mock_model_cpu.py"
    compiler = SemanticCompiler(cpu_config=CPUConfig(mode="command", command=command))
    root_result = compiler.compile(SEED_INTENT, source_name="intents/root.md")
    root_output = tmp_path / "builds" / f"root-{root_result.digest}"
    write_artifacts(root_result, root_output)
    state: dict[str, object] = {}
    root_intent_path = Path("intents/root.md")

    report = expand_recursively(
        compiler=compiler,
        root_intent_path=root_intent_path,
        root_intent=SEED_INTENT,
        root_digest=root_result.digest,
        root_output=root_output,
        root_payload=root_result.payload,
        output_root=tmp_path / "builds",
        state=state,
        config=RecursiveConfig(
            enabled=True,
            max_depth=2,
            max_breadth=1,
            max_compiles_per_scan=10,
            intent_root=tmp_path / "recursive_intents",
        ),
    )

    manifests = sorted((tmp_path / "builds" / "recursive").glob("**/manifest.json"))
    generated_intents = sorted((tmp_path / "recursive_intents").glob("**/*.md"))
    summary = root_output / "recursive" / "summary.json"

    assert report.complete is True
    assert len(report.compiled) == 2
    assert len(manifests) == 2
    assert len(generated_intents) == 2
    assert summary.exists()
    assert state[recursive_complete_key(root_intent_path, root_result.digest)] is True
