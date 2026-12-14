#!/bin/bash
set -eu
ulimit -c 0
job=${1:?Specify Scout or Exchange}
case "$job" in Scout|Exchange) ;; *) exit 2;; esac
root=/mnt/MECHA/UnrealProjects/AetherMecha
raw=$root/Saved/MovieRenders/LockNight
mkdir -p "$raw"
ed=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
g=/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Nightglass
preset=$job
if [[ "$job" == Exchange && "${2:-}" == --resume ]]; then
    start=${3:?supply a shot boundary}
    test -e "$raw/Exchange.started"
    for ((i=0; i<start; i++)); do
        printf -v name "%06d.exr" "$i"
        test "$raw/Exchange/$name" -nt "$raw/Exchange.started"
    done
    printf '%s\n' "$start" > "$raw/Resume.frame"
    bash "$(dirname "$0")/editor.sh" resume.py
    preset=FromCut
    touch "$raw/FromCut.started"
else
    touch "$raw/$job.started"
fi
"$ed" "$root/AetherMecha.uproject" "$g/L_Exchange" -game -norenderthread -norhithread -DPCVars=GroomCache.EnableStreaming=0,GeometryCache.OffloadUpdate=0 -RenderOffscreen -vulkan -windowed -resx=960 -resy=540 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync -notexturestreaming -nocrashreports "-LevelSequence=$g/LS_LockNine.LS_LockNine" "-MoviePipelineConfig=$g/MRQ_$preset.MRQ_$preset" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$raw/$job.log" >"$raw/$job.out" 2>&1
rg 'Movie Pipeline completed' "$raw/$job.log"
if rg 'Fatal error|LogMovieRenderPipeline: Error:|Failed to compile Material for platform|VK_ERROR_DEVICE_LOST' "$raw/$job.log"; then exit 1; fi
if [[ "$job" == Exchange ]];then test "$(find "$raw/$job" -name '*.exr' -newer "$raw/$job.started" | wc -l)" -eq 1705; fi
