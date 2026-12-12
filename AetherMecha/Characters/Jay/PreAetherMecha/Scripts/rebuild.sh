#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")/.." && pwd)
blender_bin=${BLENDER_BIN:-/snap/blender/current/blender}
py=${TEXTURE_PYTHON:-/home/jasonr/development/ComfyUI/.venv/bin/python}
ue=${UE_EDITOR_CMD:-/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd}
project=${AETHERMECHA_PROJECT:-/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject}
export JAY_PRE_WORK=${JAY_PRE_WORK:-/tmp/jay-pre-build}
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$JAY_PRE_WORK" "$root"/{Textures,Exports,Renders}
run_blender() { "$blender_bin" -b "${@:2}" -t 12 --python-exit-code 1 -P "$root/Scripts/$1.py"; }
run_blender source
"$py" "$root/Scripts/textures.py"
run_blender build
run_blender verify_master
run_blender render "$root/Jay_Pre_AetherMecha.blend"
run_blender export "$root/Jay_Pre_AetherMecha.blend"
run_blender verify_vrm
"$py" "$root/Scripts/sheets.py"
for item in unreal_import verify_unreal; do
 "$ue" "$project" -run=pythonscript -script="$root/Scripts/$item.py" -nullrhi -unattended -nosound -nop4 -NoSplash -abslog="$JAY_PRE_WORK/$item.log"
done
"$ue" "$project" -run=pythonscript -script="$root/Scripts/render_unreal.py" -AllowCommandletRendering -EnablePlugins=AutomationUtils -RenderOffscreen -vulkan -unattended -nosound -nop4 -NoSplash -abslog="$JAY_PRE_WORK/render_unreal.log"
