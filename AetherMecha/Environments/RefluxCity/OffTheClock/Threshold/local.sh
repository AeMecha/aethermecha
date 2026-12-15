#!/bin/bash
set -eu
scratch=/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Threshold
mkdir -p "$scratch"
py=/home/jasonr/development/ComfyUI/.venv/bin/python
export PYTHONPATH=/tmp/condenser-slice
"$py" carry.py >"$scratch/solve"
"$py" edit.py sound
bash editor.sh install.py || { grep -q 'LogPython: HOME_READY' "$scratch/install.py.log" && grep -q 'Py_FinalizeEx' "$scratch/install.py.log" || exit 2; }
bash editor.sh scout.py || { grep -q "LogPython: HOME_READY" "$scratch/scout.py.log" && grep -q Py_FinalizeEx "$scratch/scout.py.log" || exit 2; }
bash editor.sh verify.py
"$py" mrq.py Return Profile
"$py" edit.py sheet
"$py" edit.py finish
"$py" contact.py
"$py" jacket.py >"$scratch/jacket"
"$py" fingers.py >"$scratch/digits"
"$py" inspect_contact.py >"$scratch/contacts"
"$py" bounds.py >"$scratch/bounds"
"$py" qc.py >"$scratch/checked"
bash measurements.sh "$scratch" > Checks.txt
