# Architecture

Semantic Compiler is organized around one stable object: the semantic IR.

```text
vague intent
  -> compiler core
  -> semantic IR
  -> human artifacts
  -> agent artifacts
  -> ops artifacts
  -> runtime adapters
  -> evals and release gates
```

## Core Boundary

The core compiler is deterministic and local-first. It does not need a model provider to compile the first artifact package. Model-backed expansion can be added later as an adapter that proposes changes to the IR, not as hidden control flow.

## Human Boundary

Humans use the TUI or browser workbench to operate at a higher abstraction level. The interface asks for intent, then shows digest, artifact package, build phases, policy, and next safe tasks.

## Agent Boundary

Agents should start from:

- `manifest.json`
- `ir/semantic_ir.json`
- `agent/context.md`
- `agent/build_graph.md`
- `evals/checklist.md`

This is the token-efficiency contract. The agent does not need the entire original conversation unless the artifact package is insufficient.

## Runtime Boundary

The unattended loop watches an `intents/` directory, compiles changed markdown files, and writes digest-addressed builds. This gives the project a launch-once operating mode without granting unsafe external autonomy.

## Adapter Boundary

Adapters translate semantic IR into target runtimes. OpenClaw is treated as one target, not the core architecture.
