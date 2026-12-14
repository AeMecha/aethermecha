set -eu
export PYTHONPATH=/tmp/condenser-slice
PY=/home/jasonr/development/ComfyUI/.venv/bin/python
"$PY" panel_sheet.py
blender -b -t 4 --python-exit-code 1 -P anatomy.py > /tmp/meridian-hand-check.log
