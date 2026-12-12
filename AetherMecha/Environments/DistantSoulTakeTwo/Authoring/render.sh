#!/usr/bin/env bash
set -eu
case "${1-}" in TunnelReveal|ForestReveal|TunnelLead|TunnelKey|ForestLead|ForestKey) shot=$1 ;; *) exit 2 ;; esac
asset=/Game/AetherMecha/Cinematics/DistantSoul/TakeTwo
base=/mnt/MECHA/AetherMecha/Renders/DistantSoul/TakeTwo
log=/tmp/ds-taketwo
mkdir -p "$base/$shot" "$log"
/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd /mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject "$asset/L_$shot" -game -RenderOffscreen -vulkan -windowed -resx=1280 -resy=720 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync -notexturestreaming "-LevelSequence=$asset/LS_$shot.LS_$shot" "-MoviePipelineConfig=$asset/MRQ_$shot.MRQ_$shot" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$log/$shot.log" > "$log/$shot.stdout" 2>&1
rg -q 'LogMovieRenderPipeline: Movie Pipeline completed\.' "$log/$shot.log"
