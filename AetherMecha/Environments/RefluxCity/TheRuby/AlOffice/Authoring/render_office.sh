#!/bin/bash
set -eu
project=/mnt/MECHA/UnrealProjects/AetherMecha
ue=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
base=/Game/AetherMecha/Cinematics/RefluxCity/AlOffice
kind=${1:-1080}
"$ue" "$project/AetherMecha.uproject" "$base/L_TheRuby_AlOffice" -game -RenderOffscreen -vulkan -windowed -resx=960 -resy=540 -ForceRes -unattended '-ini:Engine:[Audio]:UnfocusedVolumeMultiplier=1.0' -AudioMixer -DeterministicAudio -nop4 -NoSplash -NoVSync -notexturestreaming "-LevelSequence=$base/Edit/LS_AlOffice.LS_AlOffice" "-MoviePipelineConfig=$base/Edit/MRQ_AlOffice$kind.MRQ_AlOffice$kind" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=/tmp/aloffice/render$kind.log" >"/tmp/aloffice/render$kind.stdout" 2>&1
if [[ "$kind" == 1080 ]]; then
    /home/jasonr/development/ComfyUI/.venv/bin/python "$(dirname "$0")/deliver_office.py"
fi
