#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
ue=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
base=/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime
out=/mnt/MECHA/AetherMecha/Renders/RefluxCity/TheRuby/SensualPrime
kind=${1:-1080}
mkdir -p "$out" /tmp/rubyprime/Proof
stamp="$(mktemp -t ruby-prime.XXXXXXXX)"; trap 'rm -f "$stamp"' EXIT
"$ue" "$project" "$base/L_TheRuby_SensualPrime" -game -DPCVars=GroomCache.EnableStreaming=0 -RenderOffscreen -vulkan -windowed -resx=960 -resy=540 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync -notexturestreaming "-LevelSequence=$base/Edit/LS_SensualPrime.LS_SensualPrime" "-MoviePipelineConfig=$base/Edit/MRQ_SensualPrime$kind.MRQ_SensualPrime$kind" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=/tmp/rubyprime/render$kind.log" >"/tmp/rubyprime/render$kind.stdout" 2>&1
if [[ $kind != 1080 ]]; then exit 0; fi
python3 - "$out/HouseMixFrames" "$stamp" <<'PY'
from pathlib import Path
import json,sys
end=json.loads(Path('../Source/HouseMotion/edit.json').read_text())['end'];p,t=map(Path,sys.argv[1:]);assert all((p/f'{i:06d}.jpeg').stat().st_mtime_ns >=t.stat().st_mtime_ns for i in range(end))
PY
if [[ ${RUBY_FRAMES_ONLY:-0} != 1 ]]; then ./encode_review.sh; fi
