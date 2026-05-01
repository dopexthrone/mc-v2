#!/usr/bin/env bash
set -euo pipefail

mkdir -p intents builds
uv run semantic-compiler run-loop --intents intents --out builds --once
