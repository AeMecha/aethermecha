#!/usr/bin/env bash
set -euo pipefail
ulimit -c 0
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
ed=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
root=$(dirname "$project")/Saved/MovieRenders/AfterHours
g=/Game/AetherMecha/Cinematics/RefluxCity/RyderBar/AfterHours
job=${1:?Scout, Print or Service}
case $job in Scout|Print|Service) ;; *) exit 2 ;; esac
touch "$root/$job.started"
"$ed" "$project" "$g/L_Rail" -game -norenderthread -norhithread -DPCVars=GroomCache.EnableStreaming=0,GeometryCache.OffloadUpdate=0,r.TextureStreaming=1,r.Streaming.PoolSize=1750,r.Shadow.Virtual.MaxPhysicalPages=1536,r.LumenScene.SurfaceCache.AtlasSize=2048 -RenderOffscreen -vulkan -windowed -resx=960 -resy=540 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync -nocrashreports "-LevelSequence=$g/LS_Rail.LS_Rail" "-MoviePipelineConfig=$g/MRQ_$job.MRQ_$job" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$root/$job.log" > "$root/$job.stdout" 2>&1
rg "Movie Pipeline completed" "$root/$job.log"
if rg 'VK_ERROR_DEVICE_LOST|Fatal error!|Failed to compile Material for platform|LogMovieRenderPipeline: Error:' "$root/$job.log"; then exit 1; fi
