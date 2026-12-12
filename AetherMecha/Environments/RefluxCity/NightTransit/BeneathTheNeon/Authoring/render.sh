#!/bin/bash
set -eu
mode=${1:-Review}
base=/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/BeneathTheNeon
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
"$editor" /mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject "$base/L_BeneathTheNeon" -game -norenderthread -norhithread -DPCVars=GroomCache.EnableStreaming=0 -RenderOffscreen -vulkan -windowed -resx=960 -resy=540 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync "-LevelSequence=$base/LS_BeneathTheNeon.LS_BeneathTheNeon" "-MoviePipelineConfig=$base/MRQ_Neon$mode.MRQ_Neon$mode" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=/tmp/beneathneon/$mode.log" >"/tmp/beneathneon/$mode.console" 2>&1 || rg -q 'Movie Pipeline completed' "/tmp/beneathneon/$mode.log"
rg -q 'Movie Pipeline completed' "/tmp/beneathneon/$mode.log"
