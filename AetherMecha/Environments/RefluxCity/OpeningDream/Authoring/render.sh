#!/usr/bin/env bash
set -euo pipefail
kind="${1:-Review}"
root=/Game/AetherMecha/Environments/RefluxCity/OpeningDream
out=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/BoardingBay
ue=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
seq=LS_OpeningDream
if [[ "$kind" == CleanTail || "$kind" == CityStill ]]; then seq=LS_OpeningDream_Clean; fi
mkdir -p "$out/Frames$kind"
marker="$(mktemp -t opening-dream.XXXXXXXX)"
trap 'rm -f "$marker"' EXIT
"$ue" "$project" "$root/L_OpeningDream" -game -RenderOffscreen -vulkan -windowed -resx=960 -resy=402 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync "-LevelSequence=$root/Edit/$seq.$seq" "-MoviePipelineConfig=$root/Edit/MRQ_Lantern_$kind.MRQ_Lantern_$kind" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$out/Render_$kind.log" >"$out/Console_$kind.log" 2>&1


python3 - "$out/Frames$kind" "$kind" "$marker" <<'PY_CHECK'
from pathlib import Path
import sys
folder=Path(sys.argv[1]);kind=sys.argv[2];after=Path(sys.argv[3]).stat().st_mtime_ns
start,end=(630,984) if kind=='Loader' else (1056,1284) if kind=='PlatformPerformance' else (1824,1944) if kind=='ForestLook' else (1392,1776) if kind=='CleanTail' else (1680,1681) if kind in ('CityStill','CityTitle') else (0,1992)
suffix='png' if kind in ('Final','CityStill','CityTitle') else 'jpeg'
for i in range(start,end,72 if kind=='Proof' else 1):
 p=folder/f'{i:06d}.{suffix}'
 assert p.is_file() and p.stat().st_mtime_ns>=after,(kind,i,'missing fresh frame')
PY_CHECK
if [[ "$kind" == CityStill ]]; then
  cp -- "$out/FramesCityStill/001680.png" "$out/Reflux_City_Clean.png"
fi

if [[ "$kind" == CityTitle ]]; then
  cp -- "$out/FramesCityTitle/001680.png" "$out/Reflux_City_Title.png"
fi
