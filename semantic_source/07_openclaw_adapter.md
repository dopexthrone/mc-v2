# OpenClaw Adapter Source

OpenClaw is a runtime target, not the compiler core.

The compiler should produce a runtime package that an OpenClaw adapter can lower into:

- project
- task graph
- agent roster
- role prompts
- tool permission matrix
- stop conditions
- eval checks
- release tasks

The stable object between this compiler and OpenClaw is the semantic IR. The adapter should be
replaceable without changing English compiler source.
