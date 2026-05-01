# Bootstrap

## Local

```bash
uv sync --extra dev
uv run semantic-compiler doctor
uv run pytest
uv run semantic-compiler compile examples/seed_intent.md --out builds/semantic-compiler-bootstrap
```

Without a configured LLM CPU, compile emits a diagnostic package containing the prompt and validation
state. With a configured CPU, the LLM executes `semantic_source/` and emits the semantic artifacts.

## Launch Once, Keep Compiling

Run one command:

```bash
./scripts/launch.sh
```

The launcher:

- Installs dependencies.
- Runs doctor, lint, tests, and one compile scan.
- Seeds `intents/semantic-compiler.md` if no intent exists.
- Auto-detects an Ollama model, preferring `qwen3-coder:30b`.
- Enables bounded recursive self-compilation by default.
- Installs and starts the user systemd service.
- Writes logs to `logs/semantic-compiler.log` and `logs/semantic-compiler.err.log`.

Override model selection:

```bash
SEMANTIC_COMPILER_CPU=ollama SEMANTIC_COMPILER_MODEL=qwen3-coder:30b ./scripts/launch.sh
```

Override recursion limits:

```bash
SEMANTIC_COMPILER_RECURSIVE=1 \
SEMANTIC_COMPILER_RECURSIVE_MAX_DEPTH=2 \
SEMANTIC_COMPILER_RECURSIVE_MAX_BREADTH=2 \
SEMANTIC_COMPILER_RECURSIVE_MAX_COMPILES=1 \
./scripts/launch.sh
```

Manual foreground mode:

```bash
mkdir -p intents
cp examples/seed_intent.md intents/semantic-compiler.md
uv run semantic-compiler run-loop --intents intents --out builds --interval 60
```

Every changed intent or English source change creates a new digest-addressed build directory.
Valid `next_actions` may also produce recursive child builds under `builds/recursive/`.

## User Service

Copy `ops/semantic-compiler.service` into your user systemd directory after adjusting paths:

```bash
mkdir -p ~/.config/systemd/user
cp ops/semantic-compiler.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now semantic-compiler.service
```

## Release Gate

Before promotion:

```bash
uv run pytest
uv run ruff check .
git status --short
```
