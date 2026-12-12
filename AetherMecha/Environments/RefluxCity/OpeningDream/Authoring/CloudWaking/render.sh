#!/bin/bash
set -eu
base=/Game/AetherMecha/Environments/RefluxCity/OpeningDream/CloudWaking
root=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/CloudWaking
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
"$editor" "$project" "$base/L_OpeningDream_CloudWaking" -game -RenderOffscreen -vulkan -windowed \
    -resx=960 -resy=402 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync \
    "-LevelSequence=$base/LS_OpeningDream_CloudWaking.LS_OpeningDream_CloudWaking" \
    "-MoviePipelineConfig=$base/MRQ_OpeningHand.MRQ_OpeningHand" \
    -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor \
    "-abslog=$root/Opening.log" >"$root/Opening.console" 2>&1 || grep -q 'Finished rendering last shot' "$root/Opening.log"
grep -q 'Finished rendering last shot' "$root/Opening.log"
