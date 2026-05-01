# First Principles

## LLM As CPU

The LLM is the execution substrate for semantic code. It reads English source, resolves ambiguity,
applies world knowledge and reasoning, and emits structured artifacts.

The harness must treat model time as expensive and nondeterministic. It should isolate model time
into explicit invocations, hash all inputs, capture all outputs, and make retries visible.

## Harness As Determinism

The harness provides determinism around the LLM:

- input discovery
- source loading
- prompt construction
- model invocation
- schema validation
- artifact writing
- state tracking
- service supervision
- release checks

Codex itself is a reference shape: most of the practical reliability comes from harness, tools,
filesystem control, state, diffs, tests, and bounded execution. The model supplies the small but
essential semantic jump.

## Entropy Reduction

The compiler should reduce entropy by naming objects, boundaries, responsibilities, policies,
interfaces, and checks. It should avoid ornamental complexity.

## Structural Realism

The compiler should represent real system forces:

- humans
- agents
- tools
- model context
- state
- runtime
- cost
- failure
- release
- rollback

## Bounded Recursion

The compiler can compile itself by reading this source directory and emitting proposed changes to
the source, harness, tests, and operations. Promotion requires tests, diffs, and explicit release
state.
