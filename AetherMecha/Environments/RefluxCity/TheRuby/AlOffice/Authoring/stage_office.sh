#!/bin/bash
set -eu
cd "$(dirname "$0")"
project=/mnt/MECHA/UnrealProjects/AetherMecha
dir="$project/Content/AetherMecha/Cinematics/RefluxCity/AlOffice"
archive=$(mktemp -d -p "$project/Saved" AlOfficeEdit.XXXXXX)
mkdir -p "$archive/Edit"
files=(L_TheRuby_AlOffice.umap Edit/LS_AlOffice.uasset)
for f in "${files[@]}"; do if [[ -f "$dir/$f" ]]; then mv "$dir/$f" "$archive/$f"; fi; done
if ! /tmp/rubyprime/ue "$PWD/stage_office.py" || ! rg -q 'LogPython: AL_OFFICE_SAVED' /tmp/rubyprime/stage_office.log; then
 for f in "${files[@]}"; do if [[ -f "$archive/$f" ]]; then cp --reflink=auto "$archive/$f" "$dir/$f"; fi; done
 exit 1
fi
