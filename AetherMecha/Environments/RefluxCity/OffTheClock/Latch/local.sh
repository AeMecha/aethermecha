#!/bin/bash
set -eu
scratch=/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Latch
py=/home/jasonr/development/ComfyUI/.venv/bin/python
export PYTHONPATH=/tmp/condenser-slice
"$py" carry.py >"$scratch/solve"
"$py" edit.py sound
bash editor.sh install.py || { grep -q 'LogPython: HOME_READY' "$scratch/install.py.log" && grep -q 'Py_FinalizeEx' "$scratch/install.py.log" || exit 2; }
bash editor.sh verify.py
"$py" mrq.py Return
"$py" edit.py sheet
"$py" edit.py finish
"$py" qc.py
