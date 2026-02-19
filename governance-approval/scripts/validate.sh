#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "[1/5] Verifying README quickstart references"
for p in \
  ".env.example" \
  "scripts/validate.sh" \
  "scripts/package.sh" \
  "configs/default.yaml" \
  "examples/sample_requests.json"; do
  if [ ! -f "$p" ]; then
    echo "Missing referenced file: $p"
    exit 1
  fi
done

echo "[2/5] Running tests"
pytest -q

echo "[3/5] Running lint"
ruff check .
black --check .

echo "[4/5] Checking no obvious secrets"
if rg -n "(AKIA|SECRET_KEY|API_KEY|TOKEN=|PASSWORD=)" . \
  --glob '!*.md' \
  --glob '!.env.example' \
  --glob '!scripts/validate.sh'; then
  echo "Potential secret-like token found"
  exit 1
fi

echo "[5/5] Ensuring .env.example exists"
[ -f .env.example ] || (echo ".env.example missing" && exit 1)

echo "Validation completed successfully"
