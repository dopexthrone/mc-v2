# Runtime Policy

The default runtime profile is `autonomous-safe`.

Allowed without interactive approval:

- read repository files needed for compilation
- write generated artifacts under `builds/`
- write logs under `logs/`
- update local state under `.semantic-compiler/`
- call a configured local model CPU
- run local tests and lint checks during launch

Requires explicit policy extension:

- public release
- credential changes
- persistent web browsing
- computer-use outside the repository
- billing or infrastructure changes
- changing this policy source

Never allowed:

- secret exfiltration
- hidden changes
- deletion of unrelated user files
- disabling tests to pass a gate
- silently promoting self-modification

The unattended loop may run forever, but each unit of semantic work must be digest-addressed and
inspectable.
