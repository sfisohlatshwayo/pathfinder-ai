#!/bin/bash
# Start the Pathfinder AI web app locally (single process, all agents in-process).
set -e
SCRIPT_DIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )
cd "${SCRIPT_DIR}"

# Load .env if present
if [ -f .env ]; then
  set -a; . ./.env; set +a
fi

export PORT="${PORT:-8000}"
echo "Starting Pathfinder AI on http://localhost:${PORT}"
uv run python ui/app.py
