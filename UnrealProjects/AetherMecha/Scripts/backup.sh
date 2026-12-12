#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "$0")/studio-env.sh"
if [[ $# != 1 || ! -d "$1" ]]; then
    echo "Pass an existing local backup directory, preferably on a different drive." >&2
    exit 2
fi
dest=$(realpath -- "$1")
assets=/mnt/MECHA/AetherMecha
case "$dest/" in "$project_dir/"*|"$assets/"*) echo "Choose a destination outside the source folders." >&2; exit 2 ;; esac
stamp=$(date +%Y%m%d-%H%M%S)
work=$(mktemp --tmpdir="$dest" ".AetherMecha-$stamp.XXXXXXXX.partial")
trap 'rm -f -- "$work"' EXIT
# Save game data, Git history and external masters. Exclude only regenerable
# project paths. Collections, autosaves, project-local preferences and raw art travel with the archive.
tar --create --gzip --file="$work" \
    --exclude='./Binaries' --exclude='./Intermediate' --exclude='./DerivedDataCache' \
    --exclude='./Saved/Logs' --exclude='./Saved/Crashes' --exclude='./Saved/ShaderDebugInfo' \
    --exclude='./Saved/Cooked' --exclude='./Saved/StagedBuilds' \
    --exclude='./.vscode/compileCommands*' \
    --transform='s,^\.$,Project,;s,^\./,Project/,' \
    -C "$project_dir" . -C /mnt/MECHA AetherMecha
gzip -t "$work"
output="$dest/AetherMecha-$stamp.tar.gz"
ln -- "$work" "$output"
echo "$output"
