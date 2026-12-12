#!/bin/bash
set -eu
base=/Game/AetherMecha/Environments/RefluxCity/OpeningDream/PlatformDoors
root=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/PlatformDoors
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
for name in "$@"; do
    "$editor" "$project" "$base/L_OpeningDream_PlatformDoors" -game -RenderOffscreen -vulkan -windowed -resx=960 -resy=402 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync "-LevelSequence=$base/LS_OpeningDream_PlatformDoors.LS_OpeningDream_PlatformDoors" "-MoviePipelineConfig=$base/MRQ_$name.MRQ_$name" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$root/$name.log" >"$root/$name.console" 2>&1 || grep -q 'Finished rendering last shot' "$root/$name.log"
    grep -q 'Finished rendering last shot' "$root/$name.log"
done
