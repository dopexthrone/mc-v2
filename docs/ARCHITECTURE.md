# Architecture

Semantic Compiler is organized around one corrected boundary:

- English source is the compiler.
- The LLM is the CPU.
- Python is the deterministic harness.
- Semantic IR is the primary compiled object.

```text
vague intent
  -> English compiler source
  -> LLM CPU
  -> harness validation
  -> semantic IR
  -> human artifacts
  -> agent artifacts
  -> ops artifacts
  -> runtime adapters
  -> evals and release gates
```

## Core Boundary

The core compiler source lives in `semantic_source/*.md`. It defines identity, first principles,
compile contract, harness contract, runtime policy, bootstrap loop, artifact style, and OpenClaw
adapter semantics.

The harness code must stay boring. It should not encode the semantic compiler in Python. It should
make model execution deterministic around the edges: source hashes, prompt artifacts, raw responses,
validation errors, output paths, state, logs, tests, and service supervision.

## Human Boundary

Humans use the TUI or browser workbench to operate at a higher abstraction level. The interface asks for intent, then shows digest, artifact package, build phases, policy, and next safe tasks.

## Agent Boundary

Agents should start from:

- `manifest.json`
- `ir/semantic_ir.json`
- `agent/context.md`
- `agent/build_graph.md`
- `evals/checklist.md`
- `source/semantic_source/`
- `prompt/compile_prompt.md`
- `model/validation.json`

This is the token-efficiency contract. The agent does not need the entire original conversation unless the artifact package is insufficient.

## Runtime Boundary

The unattended loop watches `intents/`, hashes intent plus English source plus model identity, invokes
the LLM CPU when the digest changes, validates output, and writes digest-addressed builds. Invalid
model output becomes a diagnostic package instead of a hidden crash.

When recursive mode is enabled, valid `next_actions` become generated child intents under
`.semantic-compiler/recursive_intents/`. The harness compiles those children breadth-first with hard
depth, breadth, and per-scan model-call limits, writing child artifacts under `builds/recursive/`.
State keys include root digest, parent digest, depth, breadth, validity, and output path.

## Adapter Boundary

Adapters translate semantic IR into target runtimes. OpenClaw is treated as one target, not the core architecture.
