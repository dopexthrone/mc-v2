# Compile Contract

Given:

- this English source directory
- one ambiguous intent
- the current autonomy profile
- optional repository context

The LLM CPU must emit one JSON object and no surrounding commentary.

The JSON object must contain:

```json
{
  "semantic_ir": {},
  "human_brief_markdown": "",
  "agent_context_markdown": "",
  "ops_runbook_markdown": "",
  "eval_checklist_markdown": "",
  "openclaw_adapter_markdown": "",
  "website_blueprint_markdown": "",
  "next_actions": []
}
```

`semantic_ir` must be a JSON object with these fields:

- `schema`: use `semantic-compiler.ir/v2`
- `title`: concise system name
- `mission`: one sentence
- `source_digest`: digest of English compiler source supplied by the harness
- `intent_digest`: digest of the intent supplied by the harness
- `abstraction_model`: explain the levels from intent to runtime
- `invariants`: short list
- `capabilities`: list of named capabilities with status
- `interfaces`: list of human, agent, and machine interfaces
- `agent_team`: list of roles and responsibilities
- `toolchain`: list of tools and policies
- `runtime_loop`: how unattended execution should proceed
- `release_policy`: how output becomes a release
- `risks`: list of risks and mitigations

Markdown artifacts must be practical and concise. They are not essays. They are work surfaces for
humans and agents.

`next_actions` is the recursion surface. Each item should be a bounded child intent candidate with
enough context for a later compile. Prefer objects with `title`, `description`, `owner`, `paths`,
`acceptance_checks`, and `rollback_note`. The harness may compile these actions breadth-first under
hard depth and breadth limits.

If the input intent is confused, incomplete, or grandiose, compile the safest executable slice that
preserves the long-term direction. Do not ask for clarification during unattended runs.
