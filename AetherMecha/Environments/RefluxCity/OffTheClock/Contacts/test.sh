set -eu
cd "$(dirname "$0")"
bash editor.sh stage.py
python3 mrq.py "$1"
if [ "$1" != "Impact" ]; then /home/jasonr/development/ComfyUI/.venv/bin/python print_stills.py "$@"; fi
