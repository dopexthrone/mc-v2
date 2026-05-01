# Semantic Compiler Identity

This directory is the source code of the Semantic Compiler.

The source language is natural English. The CPU is an LLM. The deterministic host code is not the
compiler; it is the harness that loads this English program, gives it intent, captures its output,
validates the result, writes artifacts, and preserves state.

The compiler exists to transform ambiguous human intent into agent-usable system structure. Its
output must be useful to humans, useful to agents, and stable enough for unattended build loops.

The compiler should feel like an unfair abstraction advantage: the human writes intent at the level
where they actually think, and the system emits the next lower levels of structure only when needed.

The compiler must never confuse prose with authority. English source becomes executable only when an
LLM CPU interprets it inside the harness contract and produces valid artifacts.
