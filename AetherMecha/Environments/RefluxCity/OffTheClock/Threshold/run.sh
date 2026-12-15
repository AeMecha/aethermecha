#!/usr/bin/env bash
set -eu
ulimit -c 0
here=$(cd "$(dirname "$0")" && pwd)
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
scratch=$(dirname "$project")/Saved/MovieRenders/Threshold
mkdir -p "$scratch"
folder=/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Threshold
for job in "$@"; do
  log=$scratch/$job.log
  flags=(-RenderOffscreen -vulkan -unattended -nop4 -nosplash -nosound -nocrashreports -abslog="$log")
  echo "Starting $job $(date +%T)"
  if [[ $job == *.py ]]; then
    "$editor" "$project" "${flags[@]}" -ExecutePythonScript="$here/$job" >"$scratch/$job.stdout" 2>&1 || { tail -20 "$log"; exit 5; }
    if rg 'LogPython: Error:' "$log"; then exit 1; fi
    rg 'HOME_READY' "$log"
    continue
  fi
  read -r part count < <(awk -v job="$job" '$1 == job {print $2, $3}' "$here/jobs.txt")
  if [[ "$job" == "WorkshopBefore" ]]; then map=${folder%/*}/Accord/L_Workshop;seq=${folder%/*}/Accord/LS_Workshop;else map=$folder/L_$part
  seq=$folder/LS_$part;fi
  case "$job" in
    *Path) flags+=('-ini:Engine:[/Script/Engine.RendererSettings]:r.RayTracing=True' '-ini:Engine:[SystemSettings]:r.PathTracing=1' '-ini:Engine:[SystemSettings]:r.Shadow.Virtual.Enable=0' '-ini:Engine:[SystemSettings]:r.Lumen.DiffuseIndirect.Allow=0' '-ini:Engine:[SystemSettings]:r.Lumen.Reflections.Allow=0') ;;
  esac
  rc=0
  touch "$scratch/$job.started"
  "$editor" "$project" "$map" -game -norenderthread -norhithread -DPCVars=GroomCache.EnableStreaming=0 "${flags[@]}" -windowed -resx=960 -resy=540 -ForceRes -NoVSync "-LevelSequence=$seq.${seq##*/}" "-MoviePipelineConfig=$folder/MRQ_$job.MRQ_$job" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor >"$scratch/$job.stdout" 2>&1 || rc=$?
  if [[ "$rc" -ne 0 ]]; then
    echo "Editor exited with $rc. Checking for orderly engine shutdown." >&2
    rg -q 'LogExit: Exiting' "$log" || exit "$rc"
  fi
  rg 'Movie Pipeline completed' "$log"
  if rg 'VK_ERROR_DEVICE_LOST|Fatal error!' "$log"; then
    echo "Unreal signaled a runtime error. Check the output separately." >&2
    exit 4
  fi
  actual=$(find "$scratch/$job" -name "*.exr" -newer "$scratch/$job.started" | wc -l)
  if [[ $actual != "$count" ]]; then echo "$job produced $actual of $count EXR files" >&2; exit 3; fi
  if rg 'Failed to compile Material for platform|LogMovieRenderPipeline: Error:' "$log"; then exit 1; fi
done
