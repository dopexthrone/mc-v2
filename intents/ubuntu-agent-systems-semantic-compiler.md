# Intent: Self-Compile Semantic Compiler For Agent Systems On This Ubuntu Host

Compile this repository into the next concrete shape of a Semantic Compiler for Agentic Systems,
targeted to this Ubuntu hardware.

The compiler source is natural English under `semantic_source/`. The LLM is the CPU. The Python code
is only the deterministic harness around model execution: source loading, prompt construction,
model invocation, validation, artifact writing, state, service supervision, and release checks.

The output should describe and specify a self-sustaining local Ubuntu system for compiling vague
agent-system intent into:

- semantic IR
- human-readable brief
- agent-readable context capsule
- runtime loop
- agent team definition
- tool permission matrix
- OpenClaw-style adapter contract
- Ubuntu service/runtime plan
- hardware-aware model routing plan
- release and rollback protocol
- next actions for Codex or a local coding model

## Strict Output Contract

The LLM CPU must return one JSON object with these exact top-level keys:

- `semantic_ir`
- `human_brief_markdown`
- `agent_context_markdown`
- `ops_runbook_markdown`
- `eval_checklist_markdown`
- `openclaw_adapter_markdown`
- `website_blueprint_markdown`
- `next_actions`

Do not rename these keys. Do not use aliases such as `openclaw_adapter_contract` or
`website_blueprint`. If a section is incomplete, still emit the exact key with a concise Markdown
stub and list the gap in `next_actions`.

## Target Host

- Ubuntu 24.04.3 LTS (`noble`)
- Kernel: `6.17.0-22-generic`
- Architecture: `x86_64`
- CPU: AMD Ryzen 9 9900X, 12 cores / 24 threads
- CPU features include AVX2, AVX512, AVX512 BF16, AVX512 VNNI
- RAM: 60 GiB
- Swap: 8 GiB
- GPU: NVIDIA GeForce RTX 3060, 12 GiB VRAM, driver `580.126.09`
- Storage: NVMe root filesystem, 1.8 TiB total, about 1.2 TiB free at capture time
- Local model runtime: Ollama
- Preferred LLM CPU: `qwen3-coder:30b`
- Smaller local models available: `mother:*`, `qwen3.5:4b`, `nemotron-3-nano:4b`

## Required Compile Direction

This compile should produce a practical Ubuntu-first architecture, not a generic product brief.

It should specify:

- how the compiler runs as the current user-level systemd service: `semantic-compiler.service`
- how the monitor runs from `scripts/monitor.sh` at a low-frequency cadence
- how model calls are skipped when source and intent digests are unchanged
- how `qwen3-coder:30b` should be used for semantic compiles
- how smaller models may be used for cheap route/draft tasks later
- how artifacts become the source of truth for human and agent handoff
- how the system can grow adapters and tools without moving semantics back into Python
- how self-compilation produces patches, tests, rollback notes, and release candidates

Use this repository's current local paths, not imaginary `/usr/local` or `/var/lib` deployment paths,
unless explicitly marked as a future packaging option.

## Non-Negotiables

- English source remains the compiler.
- The LLM remains the CPU.
- The harness remains small, boring, auditable, and deterministic around model time.
- Invalid model output becomes a diagnostic artifact package, not hidden failure.
- No public release or external computer-use action is allowed without an explicit policy extension.
- Every autonomous unit of work must be digest-addressed and inspectable.

## Success

The compiled artifact package should be good enough for a local coding model or Codex agent to use
as the next implementation context for building the Ubuntu-native Semantic Compiler for Agentic
Systems on this machine.
