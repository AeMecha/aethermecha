#!/usr/bin/env bash
# Save the current production trees and publish the same named revision on both remotes.
set -euo pipefail
if [[ $# != 1 || -z "$1" ]]; then
    echo "Usage: $0 milestone-name" >&2
    exit 2
fi
root=$(git -C "$(dirname -- "$0")" rev-parse --show-toplevel)
cd "$root"
tag="checkpoints/$1"
git check-ref-format "refs/tags/$tag"
branch=$(git symbolic-ref --quiet --short HEAD) || { echo 'Switch to a branch before saving a checkpoint.' >&2; exit 1; }
vault_url=$(git config --file .lfsconfig --get lfs.url)
vault=${vault_url#file://}
if [[ "$vault_url" != file:///* || "$(git --git-dir="$vault" rev-parse --is-bare-repository 2>/dev/null)" != true ]]; then
    echo "Checkpoint asset store unavailable at $vault" >&2
    exit 1
fi
if git show-ref --verify --quiet "refs/tags/$tag"; then
    if [[ $(git rev-parse "$tag^{commit}") != "$(git rev-parse HEAD)" ]] || [[ -n $(git status --porcelain) ]]; then
        echo "Checkpoint $tag already exists. Use a new name for new work." >&2
        exit 1
    fi
else
    git add -A -- .
    if ! git diff --cached --quiet || ! git rev-parse --verify HEAD >/dev/null 2>&1; then
        git commit -m "Checkpoint: $1"
    fi
    git tag -a "$tag" -m "Approved AetherMecha checkpoint: $1"
fi
# Supply the same file endpoint for both transports, including in fresh clones.
# Upload first so a published tag can always recover its binary objects.
git -c "remote.origin.lfsurl=$vault_url" -c "remote.origin.lfspushurl=$vault_url" lfs push origin "$tag"
git push --atomic "$vault" "HEAD:refs/heads/$branch" "refs/tags/$tag"
git -c "remote.origin.lfsurl=$vault_url" -c "remote.origin.lfspushurl=$vault_url" push --atomic --set-upstream origin "refs/heads/$branch" "refs/tags/$tag"
printf 'Checkpoint %s  %s\n' "$tag" "$(git rev-parse --short HEAD)"
