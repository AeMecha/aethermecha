#!/usr/bin/env bash
set -euo pipefail
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
content=/Game/AetherMecha/Cinematics/RefluxCity/FirstShift
output=/mnt/MECHA/AetherMecha/Renders/RefluxCity/TheRuby
mix=/mnt/MECHA/AetherMecha/Environments/RefluxCity/TheRuby/FirstShift/Source/SW_FirstShift_Mix.wav
preset=$content/MRQ_FirstShift1080
frames="$output/FirstShiftFrames"
mode="${1:-full}"
if [[ "$mode" == proof ]]; then
    preset=/Game/__FirstShiftReview/MRQ_FirstShiftProof
    frames=/tmp/jay-shift-film/Proof
fi
mkdir -p "$frames"
workdir="$(mktemp -d -t first-shift-render.XXXXXXXX)"
touch "$workdir/start"
echo "$workdir"
"$editor" "$project" "$content/L_FirstShift" -game -RenderOffscreen -vulkan -windowed -resx=1280 -resy=720 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync -notexturestreaming "-LevelSequence=$content/LS_FirstShift.LS_FirstShift" "-MoviePipelineConfig=$preset.${preset##*/}" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$workdir/render.log" >"$workdir/console.log" 2>&1
if [[ "$mode" == proof ]]; then exit 0; fi
python3 - "$frames" "$workdir/start" <<'PY'
from pathlib import Path
import sys
frames, marker = map(Path,sys.argv[1:])
for index in range(2160):
    image = frames / f'{index:06d}.jpeg'
    if not image.is_file() or image.stat().st_mtime_ns < marker.stat().st_mtime_ns:
        raise SystemExit(f'Missing new frame {index}')
PY
target="$output/Jay_First_Shift_at_The_Ruby.mp4"
ffmpeg -nostdin -hide_banner -loglevel error -y -framerate 24 -start_number 0 -i "$frames/%06d.jpeg" -i "$mix" -map 0:v:0 -map 1:a:0 -t 90 -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p' -c:v libx264 -preset fast -crf 17 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 320k -ar 48000 -metadata title='First Shift at The Ruby' -movflags +faststart "$output/.Jay_First_Shift_rendering.mp4"
mv -- "$output/.Jay_First_Shift_rendering.mp4" "$target"
echo "$target"
