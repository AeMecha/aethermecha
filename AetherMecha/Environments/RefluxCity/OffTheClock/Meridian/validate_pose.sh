set -eu
py=/home/jasonr/development/ComfyUI/.venv/bin/python
export PYTHONPATH=/tmp/condenser-slice
for code in audit evaluate wrist_check surface_check posture motion_check;do
 "$py" "$code.py" || exit 1
done
