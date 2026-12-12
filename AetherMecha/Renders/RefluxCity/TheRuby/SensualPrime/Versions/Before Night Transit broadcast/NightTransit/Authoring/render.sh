#!/usr/bin/env bash
set -eu
mode="${1:-Master}"
case "$mode" in Review|Master);; *) exit 2;; esac
base=/Game/AetherMecha/Cinematics/RefluxCity/NightTransit
name=LS_Jay_NightTransit
config=MRQ_NightTransit_$mode
work="${2:-/tmp/jay-night-transit}"
mkdir -p "$work"
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
"$editor" "$project" "$base/L_NightTransit" -game -norenderthread -norhithread -DPCVars=GroomCache.EnableStreaming=0 -RenderOffscreen -vulkan -windowed -resx=960 -resy=540 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync -notexturestreaming "-LevelSequence=$base/$name.$name" "-MoviePipelineConfig=$base/$config.$config" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$work/$mode.log" >"$work/$mode.console" 2>&1 || rg -q 'Movie Pipeline completed' "$work/$mode.log"
rg -q 'Movie Pipeline completed' "$work/$mode.log"

