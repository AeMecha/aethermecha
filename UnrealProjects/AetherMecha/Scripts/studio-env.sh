# Shared paths for the AetherMecha workstation scripts.
project_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
project="$project_dir/AetherMecha.uproject"
engine_dir="${AETHER_UE_ROOT:-/mnt/MECHA/Applications/UnrealEngine-5.8}/Engine"
linux_tools="$engine_dir/Build/BatchFiles/Linux"
editor="$engine_dir/Binaries/Linux/UnrealEditor"
if [[ ! -f "$project" || ! -f "$engine_dir/Build/InstalledBuild.txt" ]]; then
    echo "AetherMecha or the precompiled Unreal installation is missing." >&2
    exit 1
fi
