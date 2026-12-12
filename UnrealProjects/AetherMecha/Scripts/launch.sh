#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "$0")/studio-env.sh"
export SDL_VIDEODRIVER="${SDL_VIDEODRIVER:-x11}"
# Read project editor quality defaults ahead of the user's engine-wide overrides.
quality=(-ini:EditorSettings:[ScalabilityGroups]:sg.ShadowQuality=3
         -ini:EditorSettings:[ScalabilityGroups]:sg.GlobalIlluminationQuality=3
         -ini:EditorSettings:[ScalabilityGroups]:sg.ReflectionQuality=3
         -ini:EditorSettings:[ScalabilityGroups]:sg.EffectsQuality=3)
exec "$editor" "$project" "$@" "${quality[@]}" -ZenDataPath=/mnt/MECHA/UnrealCache/AetherMecha/Zen
