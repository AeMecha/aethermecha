#!/usr/bin/env bash
set -eu
shot="${1:?Shot name required}"
case "$shot" in TunnelBeauty|TunnelMatte|ForestBeauty|ForestMatte|TunnelReveal|ForestReveal) ;; *) exit 2 ;; esac
assets=/Game/AetherMecha/Cinematics/DistantSoul/Phosphor
renderdir=/mnt/MECHA/AetherMecha/Renders/DistantSoul/Phosphor
logs=/tmp/ds-phosphor
mkdir -p "$renderdir/$shot" "$logs"
/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd /mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject "$assets/L_$shot" -game -RenderOffscreen -vulkan -windowed -resx=1280 -resy=720 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync -notexturestreaming "-LevelSequence=$assets/LS_$shot.LS_$shot" "-MoviePipelineConfig=$assets/MRQ_$shot.MRQ_$shot" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$logs/$shot.log" >"$logs/$shot.stdout" 2>&1
