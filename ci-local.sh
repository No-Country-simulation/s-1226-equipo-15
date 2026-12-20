#!/usr/bin/env bash
# Corre en local los mismos pasos que .github/workflows/ci.yml.
# Uso: scripts/ci-local.sh [back|front|all]   (por defecto: all)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TARGET="${1:-all}"

# Mismas variables que en CI. Requiere Postgres+pgvector local (ver docs/ci.md).
export DATABASE_URL="${DATABASE_URL:-postgresql://test:test@localhost:5432/test}"
export REDIS_URL="${REDIS_URL:-redis://localhost:6379/0}"
export LLM_PROVIDER="${LLM_PROVIDER:-fake}"

step() { printf '\n\033[1;34m==> %s\033[0m\n' "$1"; }

run_back() {
  cd "$ROOT/backend"
  step "Back: dependencias"; pip install -r requirements-dev.txt
  step "Back: lint";         ruff check .
  step "Back: formato";      ruff format --check .
  step "Back: tipos";        mypy app
  step "Back: tests";        pytest --cov=app --cov-report=term-missing
  if [ -f Dockerfile ]; then
    step "Back: build";      docker build -t ai-mentor-backend:ci .
  fi
}

run_front() {
  cd "$ROOT/frontend"
  step "Front: dependencias"; npm ci
  step "Front: lint";         npm run lint
  step "Front: tipos";        npm run typecheck
  step "Front: tests";        npm test
  step "Front: build";        npm run build
}

case "$TARGET" in
  back)  run_back ;;
  front) run_front ;;
  all)   (run_back); (run_front) ;;
  *) echo "Uso: $0 [back|front|all]"; exit 2 ;;
esac

printf '\n\033[1;32mCI local OK\033[0m\n'
