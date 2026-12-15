#!/bin/bash
set -eu
scratch=/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Sill
mkdir -p "$scratch"
py=/home/jasonr/development/ComfyUI/.venv/bin/python
export PYTHONPATH=/tmp/condenser-slice
"$py" carry.py >"$scratch/solve"
"$py" edit.py sound
bash editor.sh install.py || { grep -q "LogPython: HOME_READY Crossing" "$scratch/install.py.log" && grep -q 'Py_FinalizeEx' "$scratch/install.py.log" || exit 2; }
bash editor.sh scout.py || { grep -q "LogPython: HOME_READY" "$scratch/scout.py.log" && grep -q Py_FinalizeEx "$scratch/scout.py.log" || exit 2; }
bash editor.sh verify.py || { test "$(grep -c "LogPython: HOME_READY" "$scratch/verify.py.log")" = 2 && grep -q Py_FinalizeEx "$scratch/verify.py.log" || exit 2; }
"$py" mrq.py Ceiling Return Profile
"$py" edit.py sheet
"$py" edit.py finish
"$py" contact.py
"$py" jacket.py >"$scratch/jacket"
"$py" fingers.py >"$scratch/digits"
"$py" inspect_contact.py >"$scratch/contacts"
"$py" bounds.py >"$scratch/bounds"
"$py" qc.py >"$scratch/checked"
"$py" pads.py >"$scratch/pads"
bash measurements.sh "$scratch" > Checks.txt
"$py" hair.py
dest=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OffTheClock/Sill
cp "$scratch/hair.jpg" "$dest/Hair.jpg"
ffmpeg -v error -y -i "$dest/Homeward.mp4" -vf "select='between(n,301,316)',crop=680:344:250:239,scale=310:-2,tile=4x4" -frames:v 1 -q:v 2 "$dest/Cut.jpg"
