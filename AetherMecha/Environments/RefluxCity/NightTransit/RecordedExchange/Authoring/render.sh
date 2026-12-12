#!/bin/bash
set -eu
base=/Game/AetherMecha/Cinematics/RefluxCity/NightTransit
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
work=/tmp/night-original-dialogue
"$editor" /mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject "$base/L_NightTransit" -game -norenderthread -norhithread -DPCVars=GroomCache.EnableStreaming=0 -RenderOffscreen -vulkan -windowed -resx=960 -resy=540 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync -notexturestreaming "-LevelSequence=$base/LS_Jay_NightTransit.LS_Jay_NightTransit" "-MoviePipelineConfig=$base/RecordedExchange/MRQ_RecordedExchange.MRQ_RecordedExchange" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$work/render.log" >"$work/render.console" 2>&1 || rg -q 'Movie Pipeline completed' "$work/render.log"
rg -q 'Movie Pipeline completed' "$work/render.log"
