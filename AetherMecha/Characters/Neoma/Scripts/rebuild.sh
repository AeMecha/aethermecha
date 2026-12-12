#!/usr/bin/env bash
set -euo pipefail
scripts=$(cd -- "$(dirname -- "$0")" && pwd)
character=$(dirname -- "$scripts")
export NEOMA_WORK=${NEOMA_WORK:-/tmp/neoma-handoff}
export PYTHONDONTWRITEBYTECODE=1
blender_bin=${BLENDER_BIN:-/snap/blender/current/blender}
texture_python=${TEXTURE_PYTHON:-/home/jasonr/development/ComfyUI/.venv/bin/python}
ue_cmd=${UE_EDITOR_CMD:-/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd}
project=${AETHERMECHA_PROJECT:-/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject}
mkdir -p "$NEOMA_WORK" "$character"/{Textures,Exports,Renders}
run_blender() { "$blender_bin" -b "${@:2}" -t 12 --python-exit-code 1 -P "$scripts/$1"; }
run_blender restore_base.py
"$texture_python" "$scripts/textures.py"
NEOMA_STAGE=likeness run_blender build.py
NEOMA_STAGE=likeness run_blender likeness.py "$NEOMA_WORK/likeness.blend"
run_blender build.py
run_blender verify_master.py
run_blender render.py "$character/Neoma.blend"
run_blender export.py "$character/Neoma.blend"
run_blender verify_vrm.py
"$texture_python" "$scripts/sheets.py"
for step in unreal_import verify_unreal; do
 "$ue_cmd" "$project" -run=pythonscript -script="$scripts/$step.py" -nullrhi -unattended -nosound -nop4 -NoSplash -abslog="$NEOMA_WORK/$step.log"
done
"$ue_cmd" "$project" -run=pythonscript -script="$scripts/render_unreal.py" -AllowCommandletRendering -EnablePlugins=AutomationUtils -RenderOffscreen -vulkan -unattended -nosound -nop4 -NoSplash -abslog="$NEOMA_WORK/render_unreal.log"
