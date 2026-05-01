# Autonomy Policy

The project aims for autonomous build and release loops, but every loop must be observable and bounded.

## Default Profile: autonomous-safe

Allowed:

- Read and write repository files needed for compilation.
- Write generated artifacts under `builds/` or an explicit output directory.
- Call a configured local LLM CPU.
- Run local tests, linters, and doctor checks.
- Maintain `.semantic-compiler/state.json`.
- Capture prompts, raw model responses, and validation results.
- Generate recursive child intents under `.semantic-compiler/recursive_intents/`.
- Compile recursive child intents inside configured depth, breadth, and per-scan limits.

Requires policy extension:

- Persistent web browsing.
- Computer-use outside the repository.
- Public releases.
- Credential, billing, infrastructure, or secret changes.
- Changing this policy.

Never allowed:

- Secret exfiltration.
- Hidden changes.
- Deleting unrelated user files.
- Disabling checks to pass a gate.
- Promoting a release without a manifest and tests.
- Unbounded recursive fan-out.

## Recursive Improvement Rule

Self-improvement begins as English source changes under `semantic_source/`. Those changes must
compile into artifacts, tests, release notes, and rollback notes. The compiler can generate the next
compiler task; it cannot silently promote it into trusted behavior.
