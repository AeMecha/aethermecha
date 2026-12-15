#!/bin/bash
set -eu
F=/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Tact
K=../../NightTransit/Panorama/Authoring/KiKi
PY=/home/jasonr/development/ComfyUI/.venv/bin/python
export PYTHONPATH=/tmp/condenser-slice
mkdir -p "$F"
[ -d "$F/WorkshopBefore" ] || ln -s "$F/../Fulcrum/WorkshopAfter" "$F/WorkshopBefore"
"$PY" stroke.py >"$F/poses"
"$PY" textile.py test
"$PY" textile.py >"$F/drape.log"
blender -b "$K/SK_Ryder_KiKi.blend" --python-exit-code 1 --python tailoring.py >"$F/blender" 2>&1
bash editor.sh direct.py >"$F/edit" 2>&1 || { grep -q 'LogPython: HOME_READY' "$F/direct.py.log" && grep -q 'Py_FinalizeEx' "$F/direct.py.log" || exit 1; }
bash editor.sh motion_jobs.py || { grep -q "LogPython: HOME_READY" "$F/motion_jobs.py.log" && grep -q Py_FinalizeEx "$F/motion_jobs.py.log" || exit 2; }
bash editor.sh scout.py || { grep -q "LogPython: HOME_READY" "$F/scout.py.log" && grep -q Py_FinalizeEx "$F/scout.py.log" || exit 2; }
bash editor.sh verify.py || { grep -q "LogPython: HOME_READY" "$F/verify.py.log" && grep -q Py_FinalizeEx "$F/verify.py.log" || exit 2; }
"$PY" sleeves.py
"$PY" checks.py > Checks.txt
"$PY" probe.py > Probe.txt
"$PY" mrq.py WorkshopAfter WorkshopWitness
"$PY" film.py
"$PY" quality.py
