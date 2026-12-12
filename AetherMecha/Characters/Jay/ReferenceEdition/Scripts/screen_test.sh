#!/usr/bin/env bash
set -euo pipefail
d=$(cd -- "$(dirname -- "$0")/.." && pwd)
work=${JAY_WORK:-/tmp/jay-reference}
audio_dir=${JAY_AUDIO_DIR:-$d/Base/Scene01}
out="$d/Renders/Jay_Scene01_Screen_Test.mp4"
"${BLENDER_BIN:-/snap/blender/current/blender}" -b -t 12 --python-exit-code 1 -P "$d/Scripts/dialogue.py"
ffmpeg -nostdin -v error -y -framerate 24 -i "$work/screen-test/frame_%04d.jpg" -i "$audio_dir/SW_Jay_Scene01.wav" -map 0:v:0 -map 1:a:0 -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$out"
ffmpeg -nostdin -v error -xerror -i "$out" -f null -
