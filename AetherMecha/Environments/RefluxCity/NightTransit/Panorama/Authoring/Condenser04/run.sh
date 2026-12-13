#!/usr/bin/env bash
set -eu
ulimit -c 0
here=$(cd "$(dirname "$0")" && pwd)
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
scratch=$(dirname "$project")/Saved/MovieRenders/Condenser04
mkdir -p "$scratch"
folder=/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/Condenser04
for job in "$@"; do
  log=$scratch/$job.log
  flags=(-RenderOffscreen -vulkan -unattended -nop4 -nosplash -nosound -nocrashreports -abslog="$log")
  if [[ $job == *".py" ]]; then
    "$editor" "$project" "${flags[@]}" -ExecutePythonScript="$here/$job" >"$scratch/$job.stdout" 2>&1
    if rg 'LogPython: Error:' "$log"; then exit 1; fi
    continue
  fi
  map=$folder/L_Condenser04
  seq=$folder/LS_Condenser04
  case "$job" in
    Before*) old=${folder%/*}/LookDevelopment/SurfaceBenchmark; map=$old/L_SurfaceBenchmark; seq=$old/LS_SurfaceBenchmark ;;
    Drive|Gallery|Elevation) seq=$folder/LS_$job ;;
    Path) flags+=('-ini:Engine:[/Script/Engine.RendererSettings]:r.RayTracing=True' '-ini:Engine:[SystemSettings]:r.PathTracing=1' '-ini:Engine:[SystemSettings]:r.Shadow.Virtual.Enable=0' '-ini:Engine:[SystemSettings]:r.Lumen.DiffuseIndirect.Allow=0' '-ini:Engine:[SystemSettings]:r.Lumen.Reflections.Allow=0') ;;
  esac
  if [[ $job == Path ]] && command -v nvidia-smi >/dev/null; then
    free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i 0)
    if (( free < 12500 )); then echo "Waiting for more GPU headroom before tracing. Found $free MiB available." >&2; exit 2; fi
  fi
  echo "Starting $job"
  touch "$scratch/$job.started"
  "$editor" "$project" "$map" -game -norenderthread -norhithread -DPCVars=GroomCache.EnableStreaming=0 "${flags[@]}" -windowed -resx=960 -resy=540 -ForceRes -NoVSync "-LevelSequence=$seq.${seq##*/}" "-MoviePipelineConfig=$folder/MRQ_$job.MRQ_$job" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor >"$scratch/$job.stdout" 2>&1 || true
  rg -q 'Movie Pipeline completed' "$log"
  count=10
  if [[ $job == Path ]]; then count=12; fi
  if [[ $job == Preview* ]]; then count=84; fi
  for ext in exr png; do
    if [[ $job == *Linear && $ext == png ]]; then continue; fi
    actual=$(find "$scratch/$job" -name "*.$ext" -newer "$scratch/$job.started" | wc -l)
    if [[ $actual != "$count" ]]; then echo "$job produced $actual of $count $ext files" >&2; exit 3; fi
  done
  if rg 'Failed to compile Material for platform|LogMovieRenderPipeline: Error:' "$log"; then exit 1; fi
done
