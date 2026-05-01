#!/usr/bin/env bash
set -euo pipefail

uv sync --extra dev
uv run semantic-compiler doctor
uv run pytest
uv run semantic-compiler compile examples/seed_intent.md --out builds/semantic-compiler-bootstrap
