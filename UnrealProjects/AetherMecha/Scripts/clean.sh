#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "$0")/studio-env.sh"
if (( $# > 1 )); then echo "Use --dry-run or --confirm." >&2; exit 2; fi
case "${1:---dry-run}" in
    --dry-run|--confirm) ;;
    *) echo "Use --dry-run or --confirm." >&2; exit 2 ;;
esac
for path in Binaries Binaries/Linux Intermediate Intermediate/Build; do
    [[ ! -L "$project_dir/$path" ]] || { echo "Symlink at $path. Cancelled." >&2; exit 1; }
done
shopt -s nullglob
targets=()
for path in "$project_dir"/Intermediate/Build "$project_dir"/Binaries/Linux/{AetherMechaEditor.target,UnrealEditor.modules,libUnrealEditor-AetherMecha.{so,debug,sym},libUnrealEditor-AetherMecha-[0-9]*.{so,debug,sym}}; do
    [[ ! -e "$path" ]] || targets+=("$path")
done
if (( ${#targets[@]} == 0 )); then echo "No project build products found."; exit 0; fi
printf '%s\n' "${targets[@]}"
if [[ ${1:-} == --confirm ]]; then
    if pgrep -af '^.*/UnrealEditor(-Cmd)? ' | grep -F -- "$project" >/dev/null; then
        echo "Close the AetherMecha editor first." >&2
        exit 1
    fi
    rm -r --one-file-system -- "${targets[@]}"
else
    echo "Dry run. Close the editor and builds, then pass --confirm to remove these paths."
fi
