#!/bin/bash
# Jalankan semua tes + backtest: bash test.sh
set -e
cd "$(dirname "$0")"
[ -d .venv ] || python3 -m venv .venv
. .venv/bin/activate
pip install -q -r requirements-dev.txt
pytest -s -q tests/
