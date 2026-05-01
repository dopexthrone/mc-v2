#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

service_name="${1:-semantic-compiler.service}"
refresh_seconds="${SEMANTIC_COMPILER_MONITOR_INTERVAL:-600}"

while true; do
  clear || true
  printf 'Semantic Compiler Monitor\n'
  printf 'Repo: %s\n' "$repo_root"
  printf 'Time: %s\n\n' "$(date --iso-8601=seconds)"

  printf 'Service\n'
  systemctl --user --no-pager --full status "$service_name" | sed -n '1,18p' || true

  printf '\nLatest heartbeats\n'
  tail -n 12 logs/semantic-compiler.log 2>/dev/null || printf 'No service log yet.\n'

  printf '\nState\n'
  sed -n '1,160p' .semantic-compiler/state.json 2>/dev/null || printf 'No state file yet.\n'

  printf '\nRecursive summaries\n'
  find builds -path '*/recursive/summary.json' -type f -printf '%TY-%Tm-%Td %TH:%TM %p\n' 2>/dev/null \
    | sort -r \
    | sed -n '1,6p'

  printf '\nRecent builds\n'
  find builds -maxdepth 1 -mindepth 1 -type d -printf '%TY-%Tm-%Td %TH:%TM %p\n' 2>/dev/null \
    | sort -r \
    | sed -n '1,10p'

  printf '\nPress Ctrl+C to close this monitor. Refreshes every %ss.\n' "$refresh_seconds"
  sleep "$refresh_seconds"
done
