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

mkdir -p intents builds logs .semantic-compiler "$service_dir"

if ! compgen -G "intents/*.md" > /dev/null; then
  cp examples/seed_intent.md intents/semantic-compiler.md
fi

echo "==> Installing dependencies"
uv sync --extra dev

echo "==> Verifying compiler"
uv run semantic-compiler doctor
uv run ruff check .
uv run pytest
uv run semantic-compiler run-loop --intents intents --out builds --once

echo "==> Writing user service: $service_path"
cat > "$service_path" <<SERVICE
[Unit]
Description=Semantic Compiler unattended compile loop
After=network-online.target

[Service]
Type=simple
WorkingDirectory=$repo_root
Environment=PYTHONUNBUFFERED=1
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
