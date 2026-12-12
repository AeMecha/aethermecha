#!/usr/bin/env bash
set -eu
passname="${1:?Pass name required}"
case "$passname" in ForestBeauty|ForestMatte|TunnelBeauty|TunnelMatte) ;; *) exit 2 ;; esac
base=/Game/AetherMecha/Cinematics/DistantSoul/Reflections
seq="$base/LS_$passname.LS_$passname"
cfg="$base/MRQ_$passname.MRQ_$passname"
dir=/tmp/ds-reflections
mkdir -p "$dir" "/mnt/MECHA/AetherMecha/Renders/DistantSoul/Reflections/$passname"
/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd /mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject "$base/L_$passname" -game -RenderOffscreen -vulkan -windowed -resx=1280 -resy=720 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync -notexturestreaming "-LevelSequence=$seq" "-MoviePipelineConfig=$cfg" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$dir/$passname.log" >"$dir/$passname.stdout" 2>&1
