#!/bin/bash
set -eu
n=$1
root=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/LightStudy
b=/Game/AetherMecha/Environments/RefluxCity/OpeningDream/LightStudy
map=$b/L_OpeningDream_LightStudy
e=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
"$e" "$project" "$map" -game -RenderOffscreen -vulkan -windowed -resx=960 -resy=402 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync "-LevelSequence=$b/LS_OpeningDream_LightStudy.LS_OpeningDream_LightStudy" "-MoviePipelineConfig=$b/MRQ_$n.MRQ_$n" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$root/$n.log" >"$root/$n.console" 2>&1
grep -q 'Finished rendering last shot' "$root/$n.log"
