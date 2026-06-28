# Semantic Compiler V2

Semantic Compiler V2 turns ambiguous agent-system intent into bounded build artifacts.

The core source is natural language under `semantic_source/`. The LLM is treated as the CPU. The Python package in `src/semantic_compiler/` is the deterministic harness: it loads source, builds prompts, calls the configured model, validates structured output, writes artifacts, records digests, and keeps recursive work observable.

## Abstract

Most agent systems execute raw language too early. This project separates language into source, prompt, typed IR, artifact pack, evaluation checklist, and runtime adapter. The compiler may generate the next compiler slice, but promotion stays gated by artifacts, diffs, tests, and rollback paths.

```text
raw intent
  -> English semantic source
  -> LLM CPU
  -> deterministic harness
  -> semantic IR
  -> human brief
  -> agent context pack
  -> tool and autonomy policy
  -> eval checklist
  -> runtime adapter
```

## Repository Role

This repo owns the compiler harness for the public Motherlabs spine.

- `semantic_source/` defines the compiler in controlled English.
- `src/semantic_compiler/` owns execution, validation, state, and artifact writing.
- `docs/ARCHITECTURE.md` maps the source-to-IR-to-runtime flow.
- `examples/seed_intent.md` gives the minimal compile target.
- `scripts/launch.sh` installs an unattended local compile loop.

Related repos:

- `context-world-model`: context as world-model thesis and training prototype.
- `motherforge`: governed runtime-pack compiler kernel.
- `alex-station`: QRPT interface and prompt-tree proof surface.

## Quick Start

```bash
uv sync --extra dev
uv run semantic-compiler doctor
uv run semantic-compiler compile examples/seed_intent.md --out builds/semantic-compiler-bootstrap
```

One-command unattended launch:

```bash
./scripts/launch.sh
```

The launcher verifies the repo, writes a user systemd service for the current checkout, starts the compile loop, and writes logs under `logs/`.

Override the model CPU:

```bash
SEMANTIC_COMPILER_CPU=ollama SEMANTIC_COMPILER_MODEL=qwen3-coder:30b ./scripts/launch.sh
```

Human-facing TUI:

```bash
uv run semantic-compiler tui
```

Unattended compile loop:

```bash
mkdir -p intents builds
uv run semantic-compiler run-loop --intents intents --out builds --interval 60
```

## Artifact Pack

- `manifest.json`: artifact manifest and entrypoints.
- `ir/semantic_ir.json`: stable machine-readable compiler truth.
- `human/brief.md`: compact human explanation.
- `agent/context.md`: token-efficient agent handoff capsule.
- `agent/team.yaml`: synthesized agent roles.
- `agent/toolchain.yaml`: tool contracts and permission stance.
- `ops/autonomy_policy.md`: unattended-run boundaries.
- `ops/release_loop.md`: release and promotion protocol.
- `adapters/openclaw.md`: adapter contract for OpenClaw-style runtimes.
- `evals/checklist.md`: promotion checks.
- `prompt/compile_prompt.md`: exact prompt executed by the LLM CPU.
- `model/raw_response.txt`: captured model output.
- `model/validation.json`: output validity and errors.
- `source/semantic_source/`: source snapshot used for the compile.

## Autonomy Boundary

Allowed by default:

- compile changed intents
- write generated artifacts under requested output paths
- call a configured local model CPU
- run local checks
- maintain digest-addressed state

Gated by policy:

- public releases
- persistent web or computer-use actions
- credential changes
- autonomy-policy changes
- external service mutation

## Development

```bash
uv run pytest
uv run ruff check .
```

Command CPU test path:

```bash
uv run semantic-compiler compile examples/seed_intent.md \
  --cpu command \
  --model-command "python tests/fixtures/mock_model_cpu.py" \
  --out builds/mock-cpu-valid
```

## License

Source-available, all rights reserved. See `LICENSE`, `NOTICE`, and `PROVENANCE.md`.

The code and writing are public for reading, inspection, citation, and non-commercial evaluation. Commercial use, redistribution, model training on the contents, hosted-service reuse, and relicensing require written permission from Alex Roze / Motherlabs.
