#!/usr/bin/env bash
set -eu
ulimit -c 0
here=$(cd "$(dirname "$0")" && pwd)
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
scratch=$(dirname "$project")/Saved/MovieRenders/Immersive
mkdir -p "$scratch"
base=/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/Condenser04
folder=${base%/*}/Immersive
for job in "$@"; do
  log=$scratch/$job.log
  flags=(-RenderOffscreen -vulkan -unattended -nop4 -nosplash -nosound -nocrashreports -abslog="$log")
  if [[ $job == *".py" ]]; then
    "$editor" "$project" "${flags[@]}" -ExecutePythonScript="$here/$job" >"$scratch/$job.stdout" 2>&1
    if rg 'LogPython: Error:' "$log"; then exit 1; fi
    continue
  fi
  map=$base/L_Condenser04
  seq=$folder/LS_$job
  echo "Starting $job"
  touch "$scratch/$job.started"
  "$editor" "$project" "$map" -game -norenderthread -norhithread -DPCVars=GroomCache.EnableStreaming=0 "${flags[@]}" -windowed -resx=960 -resy=540 -ForceRes -NoVSync "-LevelSequence=$seq.${seq##*/}" "-MoviePipelineConfig=$folder/MRQ_$job.MRQ_$job" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor >"$scratch/$job.stdout" 2>&1 || true
  rg -q 'Movie Pipeline completed' "$log"
  count=$(cat "$scratch/$job.count")
  for ext in exr png; do
    actual=$(find "$scratch/$job" -name "*.$ext" -newer "$scratch/$job.started" | wc -l)
    if [[ $actual != "$count" ]]; then echo "$job produced $actual of $count $ext files" >&2; exit 3; fi
  done
  if rg 'Failed to compile Material for platform|LogMovieRenderPipeline: Error:' "$log"; then exit 1; fi
done
