#!/bin/bash
set -eu
part=$1
shift
bash build.sh "$part"
TAKES="$part" bash editor.sh bench_jobs.py > "/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Meridian/jobs.$part" 2>&1 || grep 'HOME_READY' /mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Meridian/bench_jobs.py.log
python3 mrq.py "$@"
