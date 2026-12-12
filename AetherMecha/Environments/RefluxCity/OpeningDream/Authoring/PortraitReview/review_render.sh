#!/bin/bash
set -eu
root=/Game/AetherMecha/Environments/RefluxCity/OpeningDream
out=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/SkinEyeReview/Frames
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
name="$1$2"
sequence="$root/Edit/LS_OpeningDream.LS_OpeningDream"
map="$root/L_OpeningDream"
if [[ $2 == After ]]; then map="$root/PortraitReview/L_PortraitReview"; sequence="$root/PortraitReview/LS_PortraitReview.LS_PortraitReview"; fi
mkdir -p "$out/$name"
"$editor" "$project" "$map" -game -RenderOffscreen -vulkan -windowed -resx=960 -resy=402 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync "-LevelSequence=$sequence" "-MoviePipelineConfig=$root/PortraitReview/MRQ_$name.MRQ_$name" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$out/$name.log" >"$out/$name.console" 2>&1
grep -q 'Finished rendering last shot' "$out/$name.log"
