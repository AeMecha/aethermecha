#!/usr/bin/env bash
set -eu
name="$1"
root=/Game/AetherMecha/Environments/RefluxCity/OpeningDream
out=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/CinematicFinish
ue=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
mkdir -p "$out/$name"
"$ue" "$project" "$root/L_OpeningDream" -game -RenderOffscreen -vulkan -windowed -resx=960 -resy=402 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync "-LevelSequence=$root/Edit/LS_OpeningDream.LS_OpeningDream" "-MoviePipelineConfig=$root/Finish/MRQ_Dream_$name.MRQ_Dream_$name" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$out/$name.log" >"$out/$name.console" 2>&1
