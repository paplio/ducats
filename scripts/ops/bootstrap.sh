#!/usr/bin/env bash
set -euo pipefail

if ! command -v docker >/dev/null 2>&1; then
  echo "Docker is required. Install Docker Engine/Desktop first."
  exit 1
fi

if command -v apt-get >/dev/null 2>&1; then
  sudo apt-get update
  sudo apt-get install -y docker-compose-plugin avahi-daemon
fi

mkdir -p "$HOME/ducats-data/backups"
echo "Bootstrap complete."
