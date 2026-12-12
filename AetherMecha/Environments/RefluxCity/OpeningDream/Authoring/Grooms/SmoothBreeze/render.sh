#!/bin/bash
set -eu
name=$1
b=/Game/AetherMecha/Environments/RefluxCity/OpeningDream
out=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/SmoothBreeze
map=$b/L_OpeningDream;sequence=$b/Edit/LS_OpeningDream.LS_OpeningDream
if [[ $name = Quick || $name = Portrait || $name = Calm ]];then map=$b/PortraitReview/L_PortraitReview;sequence=$b/PortraitReview/LS_PortraitReview.LS_PortraitReview; fi
if [[ $name = Calm ]];then sequence=$b/Grooms/SmoothBreeze/LS_WindReference.LS_WindReference; fi
e=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
"$e" "$project" "$map" -game -RenderOffscreen -vulkan -windowed -resx=960 -resy=402 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync "-LevelSequence=$sequence" "-MoviePipelineConfig=$b/Grooms/SmoothBreeze/MRQ_$name.MRQ_$name" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$out/$name.log" >"$out/$name.console" 2>&1
grep -q 'Finished rendering last shot' "$out/$name.log"
