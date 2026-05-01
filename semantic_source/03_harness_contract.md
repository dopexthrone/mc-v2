# Harness Contract

The harness is allowed to be conventional code. It must stay boring.

The harness may:

- read English source files
- read intent files
- create model prompts
- call the configured LLM CPU
- validate JSON output
- write artifact packages
- track input and source digests
- run in a systemd loop
- report failures as artifacts

The harness must not:

- encode the compiler's semantic logic in Python
- hide model output
- silently accept invalid model output
- modify secrets
- publish releases without a release policy gate
- pretend deterministic fallback output is a full semantic compile

When no model is configured, the harness may emit a diagnostic package that explains what would have
been sent to the LLM CPU. That diagnostic output is a harness artifact, not the compiler's final
semantic output.

Every model invocation should have:

- source digest
- intent digest
- model identity
- prompt artifact
- raw response artifact
- parsed response artifact when valid
- validation errors when invalid
