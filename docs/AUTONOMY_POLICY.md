# Autonomy Policy

The project aims for autonomous build and release loops, but every loop must be observable and bounded.

## Default Profile: autonomous-safe

Allowed:

- Read and write repository files needed for compilation.
- Write generated artifacts under `builds/` or an explicit output directory.
- Run local tests, linters, and doctor checks.
- Maintain `.semantic-compiler/state.json`.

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

## Recursive Improvement Rule

Self-improvement must compile into a patch, tests, release notes, and rollback notes. The compiler can generate the next compiler task; it cannot silently promote it into trusted behavior.
