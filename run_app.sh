#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ -x .venv/bin/python ]]; then
  python_bin=.venv/bin/python
elif [[ -x venv/bin/python ]]; then
  python_bin=venv/bin/python
else
  python_bin=python3
fi
exec "$python_bin" -m streamlit run local_app.py --server.address 127.0.0.1
