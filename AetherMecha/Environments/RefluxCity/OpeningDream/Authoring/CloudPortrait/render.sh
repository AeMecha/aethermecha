#!/bin/bash
set -eu
base=/Game/AetherMecha/Environments/RefluxCity/OpeningDream/CloudPortrait
root=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/CloudPortrait
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
for name in "$@"; do
    "$editor" "$project" "$base/L_OpeningDream_CloudPortrait" -game -RenderOffscreen -vulkan "-ExecCmds=r.HairStrands.Visibility.MSAA.MeanSamplePerPixel 0.20,r.HairStrands.Visibility.Compute.MeanSamplePerPixel 0.25" -ini:Engine:[ConsoleVariables]:RHI.TransientAllocator.MinimumHeapSize=32 -ini:Engine:[ConsoleVariables]:RHI.TransientAllocator.GarbageCollectLatency=4 -windowed -resx=960 -resy=402 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync "-LevelSequence=$base/LS_OpeningDream_CloudPortrait.LS_OpeningDream_CloudPortrait" "-MoviePipelineConfig=$base/MRQ_$name.MRQ_$name" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$root/$name.log" >"$root/$name.console" 2>&1 || grep -q 'Finished rendering last shot' "$root/$name.log"
    grep -q 'Finished rendering last shot' "$root/$name.log"
done
