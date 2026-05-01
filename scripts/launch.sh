#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

service_name="semantic-compiler.service"
service_dir="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
service_path="$service_dir/$service_name"
uv_bin="${UV_BIN:-$(command -v uv || true)}"

if [[ -z "$uv_bin" ]]; then
  echo "uv is required but was not found on PATH." >&2
  exit 1
fi

detect_ollama_model() {
  if ! command -v ollama >/dev/null 2>&1; then
    return 1
  fi
  local models
  models="$(ollama list 2>/dev/null | awk 'NR > 1 {print $1}')"
  if grep -qx "qwen3-coder:30b" <<<"$models"; then
    printf '%s\n' "qwen3-coder:30b"
    return 0
  fi
  local latest_mother
  latest_mother="$(grep '^mother:' <<<"$models" | head -n 1 || true)"
  if [[ -n "$latest_mother" ]]; then
    printf '%s\n' "$latest_mother"
    return 0
  fi
  return 1
}

if [[ -z "${SEMANTIC_COMPILER_CPU:-}" ]]; then
  if [[ -n "${SEMANTIC_COMPILER_MODEL:-}" ]]; then
    export SEMANTIC_COMPILER_CPU="ollama"
  elif detected_model="$(detect_ollama_model)"; then
    export SEMANTIC_COMPILER_CPU="ollama"
    export SEMANTIC_COMPILER_MODEL="$detected_model"
  else
    export SEMANTIC_COMPILER_CPU="diagnostic"
  fi
fi

export SEMANTIC_COMPILER_TIMEOUT="${SEMANTIC_COMPILER_TIMEOUT:-900}"
export SEMANTIC_COMPILER_RECURSIVE="${SEMANTIC_COMPILER_RECURSIVE:-1}"
export SEMANTIC_COMPILER_RECURSIVE_MAX_DEPTH="${SEMANTIC_COMPILER_RECURSIVE_MAX_DEPTH:-2}"
export SEMANTIC_COMPILER_RECURSIVE_MAX_BREADTH="${SEMANTIC_COMPILER_RECURSIVE_MAX_BREADTH:-2}"
export SEMANTIC_COMPILER_RECURSIVE_MAX_COMPILES="${SEMANTIC_COMPILER_RECURSIVE_MAX_COMPILES:-1}"
export SEMANTIC_COMPILER_RECURSIVE_INTENTS="${SEMANTIC_COMPILER_RECURSIVE_INTENTS:-.semantic-compiler/recursive_intents}"

mkdir -p intents builds logs .semantic-compiler "$service_dir"

if ! compgen -G "intents/*.md" > /dev/null; then
  cp examples/seed_intent.md intents/semantic-compiler.md
fi

echo "==> Installing dependencies"
uv sync --extra dev

echo "==> LLM CPU: ${SEMANTIC_COMPILER_CPU}"
echo "==> Model: ${SEMANTIC_COMPILER_MODEL:-unset}"
echo "==> Recursive: ${SEMANTIC_COMPILER_RECURSIVE}"
echo "==> Recursive depth/breadth/scan-budget: ${SEMANTIC_COMPILER_RECURSIVE_MAX_DEPTH}/${SEMANTIC_COMPILER_RECURSIVE_MAX_BREADTH}/${SEMANTIC_COMPILER_RECURSIVE_MAX_COMPILES}"

echo "==> Verifying compiler"
uv run semantic-compiler doctor
uv run ruff check .
uv run pytest
uv run semantic-compiler run-loop --intents intents --out builds --once

echo "==> Writing user service: $service_path"
env_lines="Environment=PYTHONUNBUFFERED=1
Environment=SEMANTIC_COMPILER_CPU=${SEMANTIC_COMPILER_CPU}
Environment=SEMANTIC_COMPILER_TIMEOUT=${SEMANTIC_COMPILER_TIMEOUT}
Environment=SEMANTIC_COMPILER_RECURSIVE=${SEMANTIC_COMPILER_RECURSIVE}
Environment=SEMANTIC_COMPILER_RECURSIVE_MAX_DEPTH=${SEMANTIC_COMPILER_RECURSIVE_MAX_DEPTH}
Environment=SEMANTIC_COMPILER_RECURSIVE_MAX_BREADTH=${SEMANTIC_COMPILER_RECURSIVE_MAX_BREADTH}
Environment=SEMANTIC_COMPILER_RECURSIVE_MAX_COMPILES=${SEMANTIC_COMPILER_RECURSIVE_MAX_COMPILES}
Environment=SEMANTIC_COMPILER_RECURSIVE_INTENTS=${SEMANTIC_COMPILER_RECURSIVE_INTENTS}"
if [[ -n "${SEMANTIC_COMPILER_MODEL:-}" ]]; then
  env_lines="${env_lines}
Environment=SEMANTIC_COMPILER_MODEL=${SEMANTIC_COMPILER_MODEL}"
fi
if [[ -n "${SEMANTIC_COMPILER_MODEL_COMMAND:-}" ]]; then
  escaped_command="${SEMANTIC_COMPILER_MODEL_COMMAND//\"/\\\"}"
  env_lines="${env_lines}
Environment=\"SEMANTIC_COMPILER_MODEL_COMMAND=${escaped_command}\""
fi
cat > "$service_path" <<SERVICE
[Unit]
Description=Semantic Compiler unattended compile loop
After=network-online.target

[Service]
Type=simple
WorkingDirectory=$repo_root
$env_lines
ExecStart=$uv_bin run semantic-compiler run-loop --intents intents --out builds --interval 60
Restart=always
RestartSec=10
StandardOutput=append:$repo_root/logs/semantic-compiler.log
StandardError=append:$repo_root/logs/semantic-compiler.err.log

[Install]
WantedBy=default.target
SERVICE

echo "==> Starting service"
systemctl --user daemon-reload
systemctl --user enable "$service_name"
systemctl --user restart "$service_name"

echo "==> Service status"
systemctl --user --no-pager --full status "$service_name"

cat <<NEXT

Semantic Compiler is running.

Monitor:
  systemctl --user --no-pager --full status $service_name
  journalctl --user -u $service_name -f
  tail -f logs/semantic-compiler.log

Stop:
  systemctl --user stop $service_name

NEXT
