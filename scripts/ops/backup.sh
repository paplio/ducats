#!/usr/bin/env bash
set -euo pipefail

BACKUP_DIR="${BACKUP_DIR:-$HOME/ducats-data/backups}"
mkdir -p "$BACKUP_DIR"
STAMP="$(date +%Y%m%d_%H%M%S)"
OUT="$BACKUP_DIR/ducats_${STAMP}.sql"

docker compose exec -T db pg_dump -U ducats -d ducats > "$OUT"
echo "Backup created: $OUT"
