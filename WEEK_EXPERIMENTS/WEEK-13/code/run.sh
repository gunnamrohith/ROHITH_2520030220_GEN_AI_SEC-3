#!/bin/bash
set -eu
cd "$(dirname "$0")"
if ! command -v python3.12 >/dev/null; then
    echo "Install Python 3.12 first with: brew install python@3.12"
    exit 1
fi
for arg in "$@"; do
    if [ "$arg" = "--sparse-only" ]; then
        python3.12 lab.py "$@"
        open preview/report.html
        exit 0
    fi
done
if [ ! -x .venv/bin/python ]; then
    python3.12 -m venv .venv
fi
if ! .venv/bin/python -c 'import importlib.util as u,sys; sys.exit(u.find_spec("sentence_transformers") is None)'; then
    echo "Installing Sentence Transformers into the experiment folder..."
    .venv/bin/python -m pip install -r requirements.txt
fi
.venv/bin/python lab.py "$@"
open results/report.html
