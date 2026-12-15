#!/bin/bash
set -eu
ulimit -c 0
root=/mnt/MECHA/UnrealProjects/AetherMecha
raw=$root/Saved/MovieRenders/Sill
mkdir -p "$raw"
src=$(cd "$(dirname "$0")" && pwd)
ed=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
case "$1" in refresh.py|probe.py|install.py|direct.py|verify.py|scout.py|motion_jobs.py) ;; *) echo "Unknown build step" >&2;exit 2;; esac
"$ed" "$root/AetherMecha.uproject" -NullRHI -ExecutePythonScript="$src/$1" -unattended -nosound -nop4 -nosplash -nocrashreports -abslog="$raw/$1.log" > "$raw/$1.out" 2>&1 || {
    if grep -q "LogPython: HOME_READY" "$raw/$1.log" && grep -q Py_FinalizeEx "$raw/$1.log"; then
        echo "The editor failed at Python shutdown after saving. Check the log and reopen with verify.py before using the map." >&2
    fi
    tail -20 "$raw/$1.log"
    exit 3
}
rg "LogPython: Error" "$raw/$1.log" && exit 2
rg 'LogPython: HOME_READY' "$raw/$1.log"
