#!/bin/bash
set -eu
name="$1"
b=/Game/AetherMecha/Environments/RefluxCity/OpeningDream
out=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/GroomEdition
sequence="$b/Edit/LS_OpeningDream.LS_OpeningDream"
if [[ $name == ForestPreroll ]]; then sequence="$b/Grooms/LS_ForestHair_Preroll.LS_ForestHair_Preroll"; fi
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
"$editor" "$project" "$b/L_OpeningDream" -game -RenderOffscreen -vulkan -windowed -resx=960 -resy=402 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync "-LevelSequence=$sequence" "-MoviePipelineConfig=$b/Grooms/MRQ_$name.MRQ_$name" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$out/$name.log" > "$out/$name.console" 2>&1
grep -q 'Finished rendering last shot' "$out/$name.log"
