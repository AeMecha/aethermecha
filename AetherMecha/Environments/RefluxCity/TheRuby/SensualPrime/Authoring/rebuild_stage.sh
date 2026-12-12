#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
project=/mnt/MECHA/UnrealProjects/AetherMecha
dir="$project/Content/AetherMecha/Cinematics/RefluxCity/SensualPrime"
archive=$(mktemp -d -p "$project/Saved" RubyEdit.XXXXXX)
files=(L_TheRuby_SensualPrime.umap Edit/LS_SensualPrime.uasset)
mkdir -p "$archive/Edit" /tmp/rubyprime
for f in "${files[@]}"; do if [[ -f "$dir/$f" ]]; then mv "$dir/$f" "$archive/$f"; fi; done
if ! /mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd "$project/AetherMecha.uproject" -run=pythonscript "-script=$PWD/stage.py" -unattended -nop4 -nullrhi -nosound -abslog=/tmp/rubyprime/stage.log >/tmp/rubyprime/stage.console 2>&1; then
 for f in "${files[@]}"; do if [[ -f "$archive/$f" ]]; then cp --reflink=auto "$archive/$f" "$dir/$f"; fi; done
 exit 1
fi
