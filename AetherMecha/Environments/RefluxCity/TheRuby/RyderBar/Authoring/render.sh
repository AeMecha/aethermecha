#!/bin/bash
set -euo pipefail
ue=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
proj=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
club=/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime
cfg=/Game/AetherMecha/Cinematics/RefluxCity/RyderBar/Edit/MRQ_RyderBar
"$ue" "$proj" "$club/L_TheRuby_SensualPrime" -game -norenderthread -norhithread -DPCVars=GroomCache.EnableStreaming=0,GeometryCache.OffloadUpdate=0 -RenderOffscreen -vulkan -windowed -resx=960 -resy=540 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync -notexturestreaming "-LevelSequence=$club/Edit/LS_SensualPrime_WithSpyder.LS_SensualPrime_WithSpyder" "-MoviePipelineConfig=$cfg.MRQ_RyderBar" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=${1:-/tmp/RyderBarRender.log}"
