#!/usr/bin/env bash
set -eu
world="${1:?Tunnel or Forest}"
case "$world" in Tunnel|Forest) ;; *) exit 2 ;; esac
native=/Game/AetherMecha/Cinematics/DistantSoul
seq="$native/Voices/LS_DistantSoul_$world"
cfg="$native/Voices/MRQ_DistantSoul_$world"
out="/mnt/MECHA/AetherMecha/Renders/DistantSoul/Voices/Plates/$world"
logs="/tmp/ds-voices"
mkdir -p "$out" "$logs"
/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd /mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject "$native/Voices/L_DistantSoul_$world" -game -RenderOffscreen -vulkan -windowed -resx=1280 -resy=720 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync -notexturestreaming "-LevelSequence=$seq.${seq##*/}" "-MoviePipelineConfig=$cfg.${cfg##*/}" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$logs/$world.log" >"$logs/$world.stdout" 2>&1
