#!/usr/bin/env bash
set -euo pipefail

export PYTHONUNBUFFERED=1
export PYTHONPATH=${PYTHONPATH:-/workspace}

UVICORN_HOST=${UVICORN_HOST:-0.0.0.0}
UVICORN_PORT=${UVICORN_PORT:-8000}

python3 - <<'PY'
from app.database import Base, engine
Base.metadata.create_all(bind=engine)
print("DB initialized")
PY

exec python3 -m uvicorn app.main:app --reload --host "$UVICORN_HOST" --port "$UVICORN_PORT"

