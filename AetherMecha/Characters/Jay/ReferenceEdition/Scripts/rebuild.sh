#!/usr/bin/env bash
set -euo pipefail
d=$(cd -- "$(dirname -- "$0")/.." && pwd)
b=${BLENDER_BIN:-/snap/blender/current/blender}
py=${TEXTURE_PYTHON:-/home/jasonr/development/ComfyUI/.venv/bin/python}
ue=${UE_EDITOR_CMD:-/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd}
project=${AETHERMECHA_PROJECT:-/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject}
export JAY_WORK=${JAY_WORK:-/tmp/jay-reference}
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$JAY_WORK" "$d"/{Exports,Renders,Textures}
blender_script() { "$b" -b "${@:2}" -t 12 --python-exit-code 1 -P "$d/Scripts/$1"; }
unreal_script() {
    "$ue" "$project" -run=pythonscript "-script=$d/Scripts/$1" -unattended -nosound -nop4 -NoSplash "-abslog=$JAY_WORK/$1.log" "${@:2}"
}
"$py" "$d/Scripts/textiles.py"
JAY_LIKENESS=1 blender_script build.py
JAY_LIKENESS=1 blender_script render.py "$JAY_WORK/likeness.blend"
blender_script build.py
blender_script verify_master.py "$d/Jay_Reference.blend"
blender_script render.py "$d/Jay_Reference.blend"
blender_script export.py "$d/Jay_Reference.blend"
blender_script verify_vrm.py
JAY_EXPORT_DIALOGUE=1 blender_script dialogue.py
unreal_script unreal_import.py -nullrhi
unreal_script verify_unreal.py -nullrhi
unreal_script unreal_dialogue.py -nullrhi
unreal_script render_unreal.py -AllowCommandletRendering -EnablePlugins=AutomationUtils -RenderOffscreen -vulkan
"$py" "$d/Scripts/sheets.py"
"$d/Scripts/screen_test.sh"
