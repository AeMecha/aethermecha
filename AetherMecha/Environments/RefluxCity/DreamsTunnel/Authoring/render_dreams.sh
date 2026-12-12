#!/usr/bin/env bash
set -euo pipefail

project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
tunnel=/Game/AetherMecha/Environments/RefluxCity/DreamsTunnel
sequence="$tunnel/Performance/LS_JaysDreamsInReflux"
preset="$tunnel/Performance/MRQ_RefluxScope"
output_dir=/mnt/MECHA/AetherMecha/Renders/RefluxCity/DreamsTunnel
song='/home/jasonr/Downloads/Jays Dreams In Reflux.mp3'
timing_file="$(dirname -- "$0")/../Source/timing.json"
movie_name=Jays_Dreams_In_Reflux_Noir_Cut.mp4

mkdir -p "$output_dir/Frames"
exec 9>"$output_dir/.render.lock"
flock -n 9 || { echo 'A Reflux tunnel render is already in progress.' >&2; exit 1; }
work_dir="$(mktemp -d -t dreams-render.XXXXXXXX)"
marker="$work_dir/start"
touch "$marker"

"$editor" "$project" "$tunnel/L_DreamsTunnel" -game -RenderOffscreen -vulkan \
  -windowed -resx=1280 -resy=720 -ForceRes -unattended -nosound -nop4 \
  -NoSplash -NoVSync -notexturestreaming \
  "-LevelSequence=$sequence.LS_JaysDreamsInReflux" \
  "-MoviePipelineConfig=$preset.MRQ_RefluxScope" \
  -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor \
  "-abslog=$work_dir/movie.log" >"$work_dir/console.log" 2>&1 || {
    echo "Unreal render failed. See $work_dir/movie.log" >&2
    exit 1
  }

duration="$(python3 - "$output_dir/Frames" "$marker" "$timing_file" <<'PY'
import json
import math
import sys
from pathlib import Path

frames, marker, timing = map(Path, sys.argv[1:])
count = math.ceil(24 * json.loads(timing.read_text())['duration'])
started = marker.stat().st_mtime_ns
for i in range(count):
    frame = frames / f'{i:06d}.jpeg'
    if not frame.exists() or frame.stat().st_mtime_ns < started:
        raise SystemExit(f'Unreal did not finish rendering frame {i}.')
print(count / 24)
PY
)"

ffmpeg -nostdin -hide_banner -loglevel error -y -framerate 24 -start_number 0 \
  -i "$output_dir/Frames/%06d.jpeg" -i "$song" -map 0:v:0 -map 1:a:0 \
  -t "$duration" -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p' \
  -c:v libx264 -preset fast -crf 17 -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 320k -ar 48000 -metadata title='Jay’s Dreams in Reflux — AetherMecha' \
  -movflags +faststart "$output_dir/.Jay_rendering.mp4"

mv -- "$output_dir/.Jay_rendering.mp4" "$output_dir/$movie_name"
echo "$output_dir/$movie_name"
