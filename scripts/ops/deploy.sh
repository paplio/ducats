#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT_DIR"

if [ ! -f "$ROOT_DIR/.env" ]; then
  echo ".env is missing. Run scripts/ops/bootstrap.sh first."
  exit 1
fi

set -a
# shellcheck disable=SC1091
source "$ROOT_DIR/.env"
set +a

git pull --ff-only

docker compose pull || true
docker compose up -d --build

docker compose ps
curl -sf "http://localhost:${API_PORT:-8000}/health" >/dev/null

if command -v hostname >/dev/null 2>&1; then
  host_name="$(hostname)"
else
  host_name="rog-ally"
fi
echo "API healthy."
echo "Dashboard: http://localhost:${DASHBOARD_PORT:-3000}"
echo "LAN fallback: http://<ALLY_IP>:${DASHBOARD_PORT:-3000}"
echo "mDNS (if configured): http://${host_name}.local:${DASHBOARD_PORT:-3000}"
