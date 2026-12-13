#!/usr/bin/env bash
set -eu
mode=${1:-Proof}
case "$mode" in Proof|Final) ;; *) exit 2 ;; esac
work=/tmp/tram-panorama
mkdir -p "$work"
package=/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
"$editor" "$project" "$package/L_UpperLine" -game -norenderthread -norhithread -DPCVars=GroomCache.EnableStreaming=0 -RenderOffscreen -vulkan -windowed -resx=960 -resy=540 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync \
 "-LevelSequence=$package/LS_UpperLine.LS_UpperLine" "-MoviePipelineConfig=$package/MRQ_UpperLine_$mode.MRQ_UpperLine_$mode" \
 -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$work/$mode.log" >"$work/$mode.console" 2>&1 || rg -q 'Movie Pipeline completed' "$work/$mode.log"
rg -q 'Movie Pipeline completed' "$work/$mode.log"
