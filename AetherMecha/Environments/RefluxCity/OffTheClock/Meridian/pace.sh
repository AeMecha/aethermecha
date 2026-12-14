#!/bin/bash
set -eu
dest=/mnt/MECHA/AetherMecha/Renders/RefluxCity/OffTheClock/Meridian
cache=/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Meridian
for film in "$@";do
  ffmpeg -hide_banner -loglevel error -xerror -readrate 1 -i "$dest/Trials/$film.mp4" -filter_complex "[0:v]fps=4,scale=640:192,tile=2x16[v]" -map "[v]" -frames:v 1 -q:v 2 -y "$cache/Timing$film.jpg" -map 0:a -f null -
  echo "24 fps playback checked $film"
done
