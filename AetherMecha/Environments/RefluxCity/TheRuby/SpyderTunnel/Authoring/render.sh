#!/bin/bash
set -euo pipefail
base=/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
engine=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
run_log=${1:-$(mktemp -t ruby-underworks.XXXXXXXX.log)}
"$engine" "$project" "$base/L_Ruby_Underworks" -game -norenderthread -norhithread -DPCVars=GroomCache.EnableStreaming=0,GeometryCache.OffloadUpdate=0 -RenderOffscreen -vulkan -windowed -resx=960 -resy=540 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync \
    "-LevelSequence=$base/Edit/LS_Spyder_Underworks.LS_Spyder_Underworks" \
    "-MoviePipelineConfig=$base/Edit/MRQ_Underworks1080.MRQ_Underworks1080" \
    -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$run_log" > /dev/null || grep -q 'Movie Pipeline completed' "$run_log"
grep -q 'Movie Pipeline completed' "$run_log" || { echo "Unreal render log $run_log" >&2; exit 1; }

