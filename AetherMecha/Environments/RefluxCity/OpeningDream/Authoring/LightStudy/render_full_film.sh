#!/bin/bash
set -eu
b=/Game/AetherMecha/Environments/RefluxCity/OpeningDream/CinematicLighting
r=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/CinematicLighting
e=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
p=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
for n in "$@";do
    "$e" "$p" "$b/L_OpeningDream_CinematicLighting" -game -RenderOffscreen -vulkan -windowed -resx=960 -resy=402 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync "-LevelSequence=$b/LS_OpeningDream_CinematicLighting.LS_OpeningDream_CinematicLighting" "-MoviePipelineConfig=$b/MRQ_$n.MRQ_$n" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$r/$n.log" >"$r/$n.console" 2>&1 || { grep -q 'Finished rendering last shot' "$r/$n.log" || exit 1; }
    grep -q 'Finished rendering last shot' "$r/$n.log"
done
