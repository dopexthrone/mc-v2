# Bootstrap

## Local

```bash
uv sync --extra dev
uv run semantic-compiler doctor
uv run pytest
uv run semantic-compiler compile examples/seed_intent.md --out builds/semantic-compiler-bootstrap
```

## Launch Once, Keep Compiling

Put intent files in `intents/`:

```bash
mkdir -p intents
cp examples/seed_intent.md intents/semantic-compiler.md
uv run semantic-compiler run-loop --intents intents --out builds --interval 60
```

Every changed intent creates a new digest-addressed build directory.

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
