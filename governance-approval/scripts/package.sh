#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

bash scripts/validate.sh

OUT_DIR="dist"
mkdir -p "$OUT_DIR"
TS="$(date +%Y%m%d_%H%M%S)"
ARCHIVE="$OUT_DIR/governance-approval_${TS}.tar.gz"

tar -czf "$ARCHIVE" . \
  --exclude .git \
  --exclude .venv \
  --exclude dist \
  --exclude __pycache__ \
  --exclude .pytest_cache \
  --exclude .ruff_cache

echo "Created package: $ARCHIVE"
