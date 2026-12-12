#!/usr/bin/env bash
set -euo pipefail
version_dir="$(cd -- "$(dirname -- "$0")" && pwd)"
delivery_dir="$(cd -- "$version_dir/../.." && pwd)"
(cd "$version_dir" && sha256sum --check --status SHA256SUMS)
# Keep the displaced delivery available for an immediate switch back.
if [[ -f "$delivery_dir/Lock_Nine.mp4" ]] && ! cmp --silent "$version_dir/Lock_Nine.mp4" "$delivery_dir/Lock_Nine.mp4"; then
    revision="$(sha256sum -- "$delivery_dir/Lock_Nine.mp4" | cut -c1-12)"
    saved_dir="$delivery_dir/Versions/Before restore $revision"
    mkdir -p -- "$saved_dir"
    if [[ ! -e "$saved_dir/Lock_Nine.mp4" ]]; then
        ln -- "$delivery_dir/Lock_Nine.mp4" "$saved_dir/Lock_Nine.mp4"
    fi
    cmp --silent -- "$delivery_dir/Lock_Nine.mp4" "$saved_dir/Lock_Nine.mp4"
fi
scratch="$(mktemp "$delivery_dir/.restore-lock-nine-XXXXXXXX")"
trap 'rm -f -- "$scratch"' EXIT
cp --preserve=mode -- "$version_dir/Lock_Nine.mp4" "$scratch"
cmp --silent -- "$version_dir/Lock_Nine.mp4" "$scratch"
mv -- "$scratch" "$delivery_dir/Lock_Nine.mp4"
printf '%s\n' "Restored Lock_Nine.mp4 from the verified pre-refinement copy."

