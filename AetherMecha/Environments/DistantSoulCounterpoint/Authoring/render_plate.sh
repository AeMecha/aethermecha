#!/usr/bin/env bash
set -euo pipefail
world="${1:?Tunnel or Forest}"
mode="${2:-film}"
folder=/Game/AetherMecha/Cinematics/DistantSoul/Counterpoint
film=$folder/LS_DistantSoul_$world
preset=$folder/MRQ_DistantSoul_$world
dir=/mnt/MECHA/AetherMecha/Renders/DistantSoul/Counterpoint/Plates/$world
if [[ "$mode" == proof ]]; then
 preset=/Game/__DistantSoulReview/MRQ_DistantSoul_${world}Proof
 dir=/tmp/ds-counterpoint/Proof/$world
fi
mkdir -p "$dir"
run="$(mktemp -d -p /tmp/ds-counterpoint "${world}_${mode}.XXXXXXXX")"
touch "$run/start"
echo "$run"
/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd /mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject "$folder/L_DistantSoul_$world" -game -RenderOffscreen -vulkan -windowed -resx=1280 -resy=720 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync -notexturestreaming "-LevelSequence=$film.${film##*/}" "-MoviePipelineConfig=$preset.${preset##*/}" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$run/render.log" >"$run/stdout" 2>&1
frames="$(dirname "$0")/../Source/cut.json"
python3 - "$dir" "$run/start" "$frames" "$mode" <<'PY'
import sys,json
from pathlib import Path
folder,marker,plan=map(Path,sys.argv[1:4]);end=json.loads(plan.read_text())['frames']
for i in range(0,end,24 if sys.argv[4]=='proof' else 1):
    p=folder/f'{i:06d}.jpeg'
    assert p.is_file() and p.stat().st_mtime_ns>=marker.stat().st_mtime_ns,(folder,i)
print(folder,'verified')
PY
