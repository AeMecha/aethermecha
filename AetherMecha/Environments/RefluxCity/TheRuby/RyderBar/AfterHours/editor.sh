#!/usr/bin/env bash
set -eu
ulimit -c 0
here=$(cd "$(dirname "$0")" && pwd)
proj=/mnt/MECHA/UnrealProjects/AetherMecha
raw=$proj/Saved/MovieRenders/AfterHours
mkdir -p "$raw"
ed=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
case "$1" in survey.py|build.py|check.py|liquid.py) ;; *) exit 2;; esac
"$ed" "$proj/AetherMecha.uproject" -NullRHI -ExecutePythonScript="$here/$1" -unattended -nosound -nop4 -nosplash -nocrashreports -abslog="$raw/$1.log" >"$raw/$1.stdout" 2>&1 || { tail -24 "$raw/$1.log"; exit 1; }
rg 'LogPython: Error' "$raw/$1.log" && exit 2
rg 'RAIL_READY' "$raw/$1.log"
