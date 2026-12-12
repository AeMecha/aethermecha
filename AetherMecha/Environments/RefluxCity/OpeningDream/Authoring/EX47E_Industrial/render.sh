#!/bin/bash
set -eu
base=/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E_Industrial
root=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/EX47E_Industrial
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
for name in "$@"; do
    sequence=LS_OpeningDream_EX47E_Industrial
    if [[ "$name" != Bay && "$name" != Hero ]]; then sequence=LS_EX47E_Inspection; fi
    "$editor" "$project" "$base/L_OpeningDream_EX47E_Industrial" -game -RenderOffscreen -vulkan "-ExecCmds=r.HairStrands.Visibility.MSAA.MeanSamplePerPixel 0.20,r.HairStrands.Visibility.Compute.MeanSamplePerPixel 0.25" -ini:Engine:[ConsoleVariables]:RHI.TransientAllocator.MinimumHeapSize=16 -ini:Engine:[ConsoleVariables]:RHI.TransientAllocator.GarbageCollectLatency=2 -ini:Engine:[SystemSettings]:r.HairStrands.Strands=0 -ini:Engine:[SystemSettings]:r.LumenScene.SurfaceCache.AtlasSize=1024 -ini:Engine:[SystemSettings]:r.Streaming.PoolSize=360 -ini:Engine:[SystemSettings]:r.Shadow.Virtual.MaxPhysicalPages=384 -ini:Engine:[SystemSettings]:r.RenderTargetPoolMin=96 -ini:Engine:[SystemSettings]:r.Streaming.FullyLoadUsedTextures=0 -ini:Engine:[SystemSettings]:r.Nanite.Streaming.StreamingPoolSize=96 -windowed -resx=960 -resy=402 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync "-LevelSequence=$base/$sequence.$sequence" "-MoviePipelineConfig=$base/MRQ_$name.MRQ_$name" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$root/$name.log" >"$root/$name.console" 2>&1 || grep -q 'Finished rendering last shot' "$root/$name.log"
    grep -q 'Finished rendering last shot' "$root/$name.log"
done
