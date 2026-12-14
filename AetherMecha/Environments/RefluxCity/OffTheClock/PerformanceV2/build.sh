#!/bin/bash
set -eu
cd "$(dirname "$0")"
dst=/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/PerformanceV2
export PYTHONPATH=/tmp/condenser-slice
py=/home/jasonr/development/ComfyUI/.venv/bin/python
"$py" perform.py "$@" > "$dst/run.$1"
if ! TAKES="$*" bash editor.sh play.py > "$dst/build.$1" 2>&1;then
  rg 'LogPython: Error' "$dst/play.py.log" && exit 1
  for key in "$@";do grep -q "LogPython: HOME_READY $key " "$dst/play.py.log" || exit 1;done
  grep -q "Py_FinalizeEx" "$dst/play.py.log" || exit 1
  echo "Python VM shutdown fault after save. Use verify.py to reopen on disk."
fi
