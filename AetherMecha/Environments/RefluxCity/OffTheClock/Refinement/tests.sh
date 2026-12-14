#!/bin/bash
set -eu
export PYTHONPATH=/tmp/condenser-slice
py=/home/jasonr/development/ComfyUI/.venv/bin/python
python3 mrq.py "$1"Test
"$py" -c "from review import *;sheet('${1}Test',${2:-None})"
