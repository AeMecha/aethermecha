#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "$0")/studio-env.sh"
problems=0
check() {
    if ! "$@"; then echo "Check failed: $*" >&2; problems=1; fi
}
echo "Project $project"
echo "Installed engine $engine_dir"
check test -x "$editor"
check test -f "$engine_dir/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.dll"
check cat "$engine_dir/Build/Build.version"
echo
check "$engine_dir"/Extras/ThirdPartyNotUE/SDKs/HostLinux/Linux_x64/v26_clang-20.1.8-rockylinux8/x86_64-unknown-linux-gnu/bin/clang++ --version
check "$engine_dir/Binaries/ThirdParty/DotNet/10.0/linux-x64/dotnet" --version
for tool in git git-lfs lldb cmake ninja make code; do check "$tool" --version; done
check nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
check vulkaninfo --summary
check findmnt --mountpoint /mnt/MECHA
check findmnt --fstab --target /mnt/MECHA
check df -h "$project_dir" /mnt/MECHA/AetherMecha /mnt/MECHA/UnrealCache
check test -f "$project_dir/Content/AetherMecha/Environments/RefluxCity/TheRuby/L_RefluxCity_TheRuby.umap"
check test -s "$project_dir/.vscode/compileCommands_AetherMecha.json"
exit "$problems"
