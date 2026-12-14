set -eu
g=../../OpeningDream/Authoring/Grooms
b=../../OpeningDream/Source
tmp=/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/PerformanceV2
mkdir -p "$tmp" Source
bash "$g/build_writer.sh" "$g/strand_archive.cpp" "$tmp/archive"
blender -b "$b/Jay_CloudPortrait.blend" --python-exit-code 1 -P haircut.py -- "$b/Grooms/Jay_SkeletonReference.json" "$tmp/archive" "$PWD/Source/GR_Jay_LayeredSweep.abc"
