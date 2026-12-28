#!/bin/bash
# Jalankan aplikasi: bash run.sh
set -e
cd "$(dirname "$0")"
[ -d .venv ] || python3 -m venv .venv
. .venv/bin/activate
pip install -q -r requirements.txt
echo "Buka di browser: http://localhost:8000"
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
