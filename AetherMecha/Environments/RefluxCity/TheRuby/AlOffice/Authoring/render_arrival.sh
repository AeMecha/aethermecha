#!/bin/bash
set -eu
project=/mnt/MECHA/UnrealProjects/AetherMecha
ue=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
base=/Game/AetherMecha/Cinematics/RefluxCity/AlOffice
kind=${1:-1080}
"$ue" "$project/AetherMecha.uproject" "$base/L_TheRuby_ServiceCall" -game -DPCVars=GroomCache.EnableStreaming=0 -RenderOffscreen -vulkan -windowed -resx=960 -resy=540 -ForceRes -unattended '-ini:Engine:[Audio]:UnfocusedVolumeMultiplier=1.0' -AudioMixer -DeterministicAudio -nop4 -NoSplash -NoVSync -notexturestreaming "-LevelSequence=$base/Edit/LS_TheRuby_ServiceCall.LS_TheRuby_ServiceCall" "-MoviePipelineConfig=$base/Edit/MRQ_ServiceCall$kind.MRQ_ServiceCall$kind" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=/tmp/aloffice/service$kind.log" >"/tmp/aloffice/service$kind.stdout" 2>&1
if [[ "$kind" == 1080 && ${RUBY_FRAMES_ONLY:-0} != 1 ]]; then
    /home/jasonr/development/ComfyUI/.venv/bin/python "$(dirname "$0")/deliver_arrival.py"
fi
