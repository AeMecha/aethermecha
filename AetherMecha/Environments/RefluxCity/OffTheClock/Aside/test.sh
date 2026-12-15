#!/bin/bash
set -eu
py=/home/jasonr/development/ComfyUI/.venv/bin/python
raw=/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Aside
"$py" act.py
bash editor.sh direct.py >"$raw/build.txt" 2>&1 || { tail -10 "$raw/build.txt"; exit 1; }
"$py" mrq.py "${1:-WorkshopScout}"
