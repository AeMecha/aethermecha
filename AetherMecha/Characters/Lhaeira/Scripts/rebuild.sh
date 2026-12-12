#!/usr/bin/env bash
# Run from any directory. The source, runtime exports and checks use sibling folders.
set -euo pipefail
script_dir=$(cd -- "$(dirname -- "$0")" && pwd)
asset_dir=$(dirname -- "$script_dir")
blender_bin=${BLENDER_BIN:-/snap/blender/current/blender}
python_bin=${TEXTURE_PYTHON:-/home/jasonr/development/ComfyUI/.venv/bin/python}
ue_bin=${UE_EDITOR_CMD:-/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd}
project_file=${AETHERMECHA_PROJECT:-/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject}
export LHAEIRA_WORK=${LHAEIRA_WORK:-/tmp/lhaeira-build}
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$LHAEIRA_WORK" "$asset_dir"/{Renders,Exports,Textures}
# --python-exit-code must precede the script in Blender's ordered command line.
run_script() { "$blender_bin" -b "${@:2}" -t 16 --python-exit-code 1 -P "$script_dir/$1"; }
run_script prepare.py
"$python_bin" "$script_dir/textures.py"
LHAEIRA_STAGE=likeness run_script build.py
LHAEIRA_STAGE=likeness run_script render.py "$LHAEIRA_WORK/likeness.blend"
run_script build.py
run_script render.py "$asset_dir/Lhaeira.blend"
run_script portrait.py "$asset_dir/Lhaeira.blend"
run_script export.py "$asset_dir/Lhaeira.blend"
run_script verify_vrm.py
"$python_bin" "$script_dir/verify_seams.py"
"$python_bin" "$script_dir/contact_sheets.py"
for entry in unreal_import.py verify_unreal.py; do
 "$ue_bin" "$project_file" -run=pythonscript -script="$script_dir/$entry" -nullrhi -unattended -nosound -nop4 -NoSplash -abslog="$LHAEIRA_WORK/$entry.log"
done
"$ue_bin" "$project_file" -run=pythonscript -script="$script_dir/render_unreal.py" -AllowCommandletRendering -EnablePlugins=AutomationUtils -RenderOffscreen -vulkan -unattended -nosound -nop4 -NoSplash -abslog="$LHAEIRA_WORK/render_unreal.log"
