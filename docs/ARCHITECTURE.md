# Architecture

Semantic Compiler V2 is organized around one boundary:

```text
English source is the compiler.
The LLM is the CPU.
Python is the harness.
Semantic IR is the primary compiled object.
```

## Compiler Graph

```mermaid
flowchart TD
  A[Raw intent] --> B[semantic_source/*.md]
  B --> C[Prompt builder]
  C --> D[LLM CPU]
  D --> E[Raw response]
  E --> F[JSON validator]
  F --> G[semantic_ir.json]
  G --> H[Human brief]
  G --> I[Agent context pack]
  G --> J[Toolchain policy]
  G --> K[Autonomy policy]
  G --> L[Runtime adapters]
  G --> M[Eval checklist]
```

## Source Layer

```yaml
semantic_source:
  owns: compiler_meaning
  files:
    - identity
    - first_principles
    - compile_contract
    - harness_contract
    - runtime_policy
    - bootstrap_loop
    - artifact_style
    - openclaw_adapter
```

The source layer is human-readable but not casual prose. It is constrained language whose job is to lower ambiguity before model execution.

## Harness Layer

```yaml
harness:
  owns: deterministic_edges
  receives:
    - intent
    - semantic_source_snapshot
    - model_identity
  emits:
    - prompt
    - raw_response
    - validation_report
    - semantic_ir
    - artifact_pack
  records:
    - source_hash
    - intent_hash
    - model_config
    - output_path
```

The harness should stay boring. It does not hide the compiler in Python. It makes the semantic compiler inspectable, replayable, and testable.

## Runtime Layer

The unattended loop watches `intents/`, hashes intent plus English source plus model identity, invokes the LLM CPU when the digest changes, validates output, and writes digest-addressed builds.

Invalid model output becomes a diagnostic artifact. It must not be silently promoted.

## Recursive Layer

Recursive mode may create child intents from valid `next_actions`.

Boundaries:

- max depth
- max breadth
- max model calls per scan
- digest-addressed child state
- validation before promotion

## Adapter Layer

Adapters translate semantic IR into target runtimes. OpenClaw is one target, not the core architecture.

```yaml
adapter:
  input: semantic_ir
  output: runtime_specific_contract
  blocks:
    - credential_change_without_gate
    - public_release_without_gate
    - hidden_external_action
```
