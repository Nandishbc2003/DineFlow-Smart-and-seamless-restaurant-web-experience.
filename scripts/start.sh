#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
echo "Starting Cluck & Crust on http://localhost:${PORT:-8000}"
python3 backend/run.py
