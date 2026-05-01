# Bootstrap Loop

The first loop is:

1. Load English source.
2. Load every intent file.
3. Compute a combined digest from source, intent, profile, model, and harness version.
4. Skip work when the combined digest is unchanged.
5. Invoke the LLM CPU when work changed.
6. Validate output against the compile contract.
7. Write human, agent, machine, ops, adapter, eval, prompt, and raw-response artifacts.
8. Update state only after artifacts are written.
9. Keep the systemd service running and observable.

The second loop is self-compilation:

1. Treat improvements to this source directory as compiler source changes.
2. Recompile the seed intent after source changes.
3. Emit next actions that can become issues, branches, or agent tasks.
4. Keep the harness small and auditable.
5. Grow adapters and tools around the source, not inside it.

Success is not a perfect first compile. Success is a loop that can keep converting ambiguous intent
into safer, clearer, more executable structure while preserving evidence.
