#!/usr/bin/env bash
set -euo pipefail
kind="${1:-UHD}"
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
ue=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
b=/Game/AetherMecha/Environments/BeachNight
out=/mnt/MECHA/AetherMecha/Renders/BeachNight
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$out"
stamp="$(mktemp -t beach-start.XXXXXX)"
trap 'rm -f "$stamp"' EXIT
"$ue" "$project" "$b/L_Beach_Night" -game -RenderOffscreen -vulkan -windowed -resx=1280 -resy=720 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync -notexturestreaming "-LevelSequence=$b/Edit/LS_Beach_OrangeLight.LS_Beach_OrangeLight" "-MoviePipelineConfig=$b/Edit/MRQ_Beach_$kind.MRQ_Beach_$kind" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$out/Render_$kind.log" > "$out/Console_$kind.log" 2>&1
if [[ "$kind" == Proof ]]; then exit 0; fi
python3 - "$out/Frames$kind" "$stamp" <<'PY'
import sys
from pathlib import Path
p,marker=map(Path,sys.argv[1:])
assert all((p/f'{i:06d}.jpeg').stat().st_mtime_ns >= marker.stat().st_mtime_ns for i in range(2112))
PY
for h in 1080 2160; do
  if [[ "$h" == 2160 && "$kind" != UHD ]]; then continue; fi
  f="$out/Beach_Night_Shoreline_Reveal_${h}p.mp4"
  ffmpeg -nostdin -y -loglevel error -framerate 24 -i "$out/Frames$kind/%06d.jpeg" -i "$here/../Source/BeachNight_Master.wav" -map 0:v:0 -map 1:a:0 -t 88 -vf "scale=-2:$h:flags=lanczos:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -threads 10 -preset fast -crf 17 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 320k -ar 48000 -metadata title='The Light Beyond the Strand · Shoreline Reveal' -movflags +faststart "$f.partial.mp4"
  mv -- "$f.partial.mp4" "$f"
done
