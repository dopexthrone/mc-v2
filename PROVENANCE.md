# Provenance

status: public_source_available
owner: Alex Roze / Motherlabs
canonical_repo: dopexthrone/mc-v2
first_public_release: 2026-06-28

## Origin

Semantic Compiler V2 comes from the Motherlabs compiler line.

It records the operating boundary:

```text
English source is compiler source.
The LLM is the CPU.
Python is the deterministic harness.
Semantic IR is the promoted artifact.
```

## Public Boundary

The public repository contains compiler source, harness code, examples, tests,
and docs. It does not publish private runtime state, credentials, local memory,
or unreviewed operator archives.

## Relationship To The Spine

```text
context-world-model:
  owns: thesis_and_training_prototype
mc-v2:
  owns: semantic_compiler_harness
motherforge:
  owns: governed_runtime_pack_kernel
alex-station:
  owns: local_interface_and_QRPT_surface
```

## Rights

All rights are retained by Alex Roze / Motherlabs unless a separate written
license says otherwise.
