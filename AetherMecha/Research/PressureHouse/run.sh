#!/usr/bin/env bash
set -eu
ulimit -c 0
here=$(cd "$(dirname "$0")" && pwd)
base=$(realpath "$here/../../..")
editor=$base/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=$base/UnrealProjects/AetherMecha/AetherMecha.uproject
scratch=$(dirname "$project")/Saved/MovieRenders/PressureHouse
mkdir -p "$scratch"
folder=/Game/AetherMecha/Research/PressureHouse
for job in "$@"; do
  log=$scratch/$job.log
  flags=(-RenderOffscreen -vulkan -unattended -nop4 -nosplash -nosound -nocrashreports -abslog="$log")
  if [[ $job == *.py ]]; then
    "$editor" "$project" "${flags[@]}" -ExecutePythonScript="$here/$job" >"$scratch/$job.stdout" 2>&1 || { tail -30 "$log"; exit 1; }
    if rg 'LogPython: Error:|Failed to compile Material for platform' "$log"; then exit 1; fi
    continue
  fi
  map=$folder/L_Inspection
  if [[ $job == Archive* ]]; then map=$folder/L_Archive; fi
  if [[ $job == Hero* ]]; then map=$folder/L_PressureHouse; fi
  seq=$folder/LS_${job%Test}
  flags+=('-ini:Engine:[/Script/Engine.RendererSettings]:r.RayTracing=True' '-ini:Engine:[SystemSettings]:r.PathTracing=1' '-ini:Engine:[SystemSettings]:r.Shadow.Virtual.Enable=0' '-ini:Engine:[SystemSettings]:r.Lumen.DiffuseIndirect.Allow=0' '-ini:Engine:[SystemSettings]:r.Lumen.Reflections.Allow=0')
  echo "Starting $job"
  touch "$scratch/$job.started"
  "$editor" "$project" "$map" -game -norenderthread -norhithread -DPCVars=GroomCache.EnableStreaming=0 "${flags[@]}" -windowed -resx=960 -resy=540 -ForceRes -NoVSync "-LevelSequence=$seq.${seq##*/}" "-MoviePipelineConfig=$folder/MRQ_$job.MRQ_$job" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor >"$scratch/$job.stdout" 2>&1 || true
  rg 'Movie Pipeline completed' "$log"
  for ext in exr png; do
    test "$(find "$scratch/$job" -name "*.$ext" -newer "$scratch/$job.started" | wc -l)" == 1
  done
  if rg 'Failed to compile Material for platform|LogMovieRenderPipeline: Error:' "$log"; then exit 1; fi
done
