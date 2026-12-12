#!/bin/bash
set -eu
engine=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
base=/Game/AetherMecha/Environments/RefluxCity/OpeningDream/ForestBreeze
out=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/ForestBreeze
"$engine" "$project" "$base/L_OpeningDream_ForestBreeze" -game -RenderOffscreen -vulkan -windowed -resx=960 -resy=402 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync "-LevelSequence=$base/LS_ForestBreeze_Render.LS_ForestBreeze_Render" "-MoviePipelineConfig=$base/MRQ_Forest.MRQ_Forest" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$out/ForestWarm.log" >"$out/ForestWarm.console" 2>&1 || grep -q 'Finished rendering last shot' "$out/ForestWarm.log"
grep -q 'Finished rendering last shot' "$out/ForestWarm.log"
