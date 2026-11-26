#!/usr/bin/env sh
set -eu
python3 "$(dirname "$0")/src/main.py" --output "${1:-result.yaml}"
