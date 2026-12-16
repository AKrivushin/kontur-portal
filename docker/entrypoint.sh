#!/bin/bash
set -euo pipefail

export PORTAL_PORT="${PORTAL_PORT:-8775}"

python /app/server.py --port "$PORTAL_PORT" --data-dir /app/runtime &
server_pid=$!
python /app/docker/proxy.py &
proxy_pid=$!

cleanup() {
  trap - EXIT INT TERM
  kill "$server_pid" "$proxy_pid" 2>/dev/null || true
  wait "$server_pid" "$proxy_pid" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

wait -n "$server_pid" "$proxy_pid"
