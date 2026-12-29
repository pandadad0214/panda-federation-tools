#!/usr/bin/env bash
# Non-mutating checks for local use before tagging.
# CI, the Release workflow, and the MCP Registry workflows enforce the same checks.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ ! -f uv.lock ]]; then
  echo "::error::uv.lock is missing. Run 'uv lock' and commit uv.lock before tagging." >&2
  exit 1
fi

if ! uv lock --check; then
  echo "::error::uv.lock is out of date or could not be verified. Run 'uv lock', commit uv.lock, and retry before tagging." >&2
  exit 1
fi

uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
echo "Release checks passed: uv.lock, Ruff lint, and Ruff formatting."
