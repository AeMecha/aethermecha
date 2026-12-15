#!/bin/bash
# Build the review films from rendered scene-linear plates in the Meridian scratch folder.
set -eu
cd "$(dirname "$0")"
export PYTHONPATH=/tmp/condenser-slice
py=/home/jasonr/development/ComfyUI/.venv/bin/python
folder=/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Meridian
"$py" check.py > "$folder/check"
for step in finish preserve integrated_reel compare stills continuity; do
    "$py" "$step.py"
done
