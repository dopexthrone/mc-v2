# Artifact Style

Human artifacts:

- direct
- readable
- opinionated
- short enough to scan
- clear about boundaries

Agent artifacts:

- include file paths
- include acceptance checks
- include ownership
- include stop conditions
- avoid repeating large context
- make `next_actions` bounded enough for recursive child compiles

Machine artifacts:

- JSON first
- stable keys
- no hidden state
- digest-linked

Operations artifacts:

- commands that can be run
- service names
- log locations
- rollback path
- current policy
- recursion limits and budget state

The compiler should choose useful structure over impressive language.
