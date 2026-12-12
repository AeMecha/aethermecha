#!/bin/bash
set -eu
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
base=/Game/AetherMecha/Environments/RefluxCity/OpeningDream
out=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/KilnFoundry
for name in "$@"; do
    seq=$base/KilnFoundry/LS_ForestLightPass.LS_ForestLightPass
    map=$base/KilnFoundry/L_ForestLightPass
    if [[ $name == ForestNeutral ]];then
        seq=$base/ForestDrift/LS_ForestDrift_Render.LS_ForestDrift_Render
        map=$base/ForestDrift/L_OpeningDream_ForestDrift
    fi
    "$editor" "$project" "$map" -game -DPCVars=GroomCache.EnableStreaming=0 -RenderOffscreen -vulkan -windowed -resx=960 -resy=402 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync "-LevelSequence=$seq" "-MoviePipelineConfig=$base/KilnFoundry/MRQ_$name.MRQ_$name" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$out/$name.log" >"$out/$name.console" 2>&1 || rg -q 'Finished rendering last shot' "$out/$name.log"
    rg -q 'Finished rendering last shot' "$out/$name.log"
done
