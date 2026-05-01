# OpenClaw Adapter

Semantic Compiler should run above OpenClaw.

The compiler owns:

- Intent normalization.
- Semantic IR.
- Token-efficient agent handoff.
- Tool permission matrix.
- Evaluation checklist.
- Release loop.

OpenClaw owns:

- Runtime execution.
- Agent orchestration.
- Tool invocation.
- Logs and task state.

## Minimal Adapter Contract

Input:

- `ir/semantic_ir.json`
- `agent/team.yaml`
- `agent/toolchain.yaml`
- `evals/checklist.md`

Output:

- Runtime project ID.
- Task graph IDs.
- Agent run IDs.
- Log URLs or local log paths.
- Final status and failed checks.

## First Mapping

```text
semantic_ir.capabilities -> OpenClaw task groups
semantic_ir.agent_team -> OpenClaw agents
semantic_ir.toolchain -> OpenClaw tool permissions
semantic_ir.evaluations -> OpenClaw stop conditions
semantic_ir.release_loop -> OpenClaw promotion task
```
