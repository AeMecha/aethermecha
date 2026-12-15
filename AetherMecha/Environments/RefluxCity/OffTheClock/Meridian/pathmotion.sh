#!/bin/bash
set -eu
cd "$(dirname "$0")"
export PYTHONPATH=/tmp/condenser-slice
py=/home/jasonr/development/ComfyUI/.venv/bin/python
if ! bash editor.sh motion_jobs.py; then
    log=/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Meridian/motion_jobs.py.log
    grep -q Py_FinalizeEx "$log" || exit 1
    if grep -q "LogPython: Error" "$log"; then exit 1; fi
    for part in Workshop Delivery Supper; do
        grep -q "LogPython: HOME_READY ${part}MotionPath " "$log" || exit 1
    done
    echo "Shutdown after save. Reopening each preset in a separate MRQ process."
fi
python3 mrq.py WorkshopMotionPath DeliveryMotionPath SupperMotionPath
"$py" matched.py
