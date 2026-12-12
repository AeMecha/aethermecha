#!/bin/bash
set -eu
engine=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
base=/Game/AetherMecha/Environments/RefluxCity/OpeningDream/ForestDrift
out=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/ForestDrift
render_pass() {
    local pass_name="$1" preset="$2"
    local log="$out/$pass_name.log"
    "$engine" "$project" "$base/L_OpeningDream_ForestDrift" -game -DPCVars=GroomCache.EnableStreaming=0 \
        -RenderOffscreen -vulkan -windowed -resx=960 -resy=402 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync \
        "-LevelSequence=$base/LS_ForestDrift_Render.LS_ForestDrift_Render" "-MoviePipelineConfig=$base/$preset.$preset" \
        -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor \
        "-abslog=$log" >"$out/$pass_name.console" 2>&1 || grep -q 'Finished rendering last shot' "$log"
    grep -q 'Finished rendering last shot' "$log"
}
render_pass ForestWarm MRQ_Forest
render_pass ForestPlate MRQ_ForestCleanPlate
render_pass FiberFocus MRQ_FiberFocus
render_pass FiberBackground MRQ_FiberBackground
