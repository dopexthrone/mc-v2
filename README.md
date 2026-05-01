# Semantic Compiler

Semantic Compiler turns vague agentic-system intent into low-entropy build artifacts.

The compiler source is natural English under `semantic_source/`. The LLM is the CPU. The Python in
`src/semantic_compiler/` is only the deterministic harness: it loads English source, builds prompts,
calls the configured model, validates JSON, writes artifacts, tracks digests, and keeps the runtime
loop observable.

This repo is the first local bootstrap. It is designed to run unattended while keeping model time,
self-improvement, and release promotion explicit and reversible.

## Quick Start

```bash
uv sync --extra dev
uv run semantic-compiler doctor
uv run semantic-compiler compile examples/seed_intent.md --out builds/semantic-compiler-bootstrap
```

One command unattended launch:

```bash
./scripts/launch.sh
```

This verifies the repo, installs a user systemd service, starts the 60-second compile loop, and writes logs under `logs/`.
The command is safe to rerun; it refreshes the service file and restarts the loop.

The launcher auto-detects an Ollama model, preferring `qwen3-coder:30b` when present. Override it:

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

Browser workbench:

```bash
xdg-open web/index.html
```

## What It Emits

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

## Autonomy Stance

The compiler is built for autonomous operation, not uncontrolled self-mutation.

Allowed by default:

- Compile changed intents.
- Write generated artifacts under requested output paths.
- Call a configured local model CPU.
- Run local checks.
- Maintain digest-addressed state.

Gated by policy:

- Public releases.
- Persistent web or computer-use actions.
- Credential changes.
- Changes to the autonomy policy itself.

This keeps recursive improvement practical: the English compiler can propose the next compiler slice,
but promotion requires artifacts, tests, diffs, and rollback paths.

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

## GitHub Setup

The repo includes GitHub Actions CI and issue/PR templates. The first remote is intended to be private by default until release policy is intentionally widened.
