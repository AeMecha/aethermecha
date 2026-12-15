#!/bin/bash
# Run from this directory in a workspace with the checkpoint assets hydrated.
set -eu
cd "$(dirname "$0")"
export PYTHONPATH=/tmp/condenser-slice
py=/home/jasonr/development/ComfyUI/.venv/bin/python
if [[ ${1:-} == --presets ]]; then
    bash editor.sh motion_jobs.py
fi
if [[ ${1:-} != --print-only ]]; then
    "$py" mrq.py WorkshopFull DeliveryFull SupperCarry SupperCeiling SupperDinner
fi
"$py" assemble.py
"$py" qc.py > Checks.txt
"$py" inspect_reels.py first walk closing
"$py" match.py > Match.txt
