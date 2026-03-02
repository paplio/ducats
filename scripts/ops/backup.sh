#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT_DIR"

if [ -f "$ROOT_DIR/.env" ]; then
  set -a
  # shellcheck disable=SC1091
  source "$ROOT_DIR/.env"
  set +a
fi

BACKUP_DIR="${BACKUP_DIR:-$HOME/ducats-data/backups}"
mkdir -p "$BACKUP_DIR"
STAMP="$(date +%Y%m%d_%H%M%S)"
OUT="$BACKUP_DIR/ducats_${STAMP}.sql"

docker compose exec -T db pg_dump -U "${POSTGRES_USER:-ducats}" -d "${POSTGRES_DB:-ducats}" > "$OUT"
echo "Backup created: $OUT"
