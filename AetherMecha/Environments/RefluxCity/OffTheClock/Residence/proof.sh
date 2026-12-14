#!/bin/bash
set -e
cd "$(dirname "$0")"
bash editor.sh setdress.py
python3 mrq.py "$@"
