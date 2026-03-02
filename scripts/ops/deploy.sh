#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT_DIR"

git pull --ff-only

docker compose pull || true
docker compose up -d --build

docker compose ps
curl -sf http://localhost:8000/health && echo "API healthy"
