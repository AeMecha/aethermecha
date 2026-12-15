#!/bin/bash
set -eu
export PYTHONPATH=/tmp/condenser-slice
py=/home/jasonr/development/ComfyUI/.venv/bin/python
f=/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Accord
"$py" act.py >"$f/performance.log"
bash editor.sh direct.py >"$f/direct_status" 2>&1 || { grep -q 'HOME_READY' "$f/direct.py.log" && grep -q Py_FinalizeEx "$f/direct.py.log" || { grep 'LogPython: Error:' "$f/direct.py.log";exit 1; }; }
"$py" mrq.py "$@"
