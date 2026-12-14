#!/bin/bash
set -eu
cd /mnt/MECHA
export GIT_SSH_COMMAND="ssh -o BatchMode=yes -o ConnectTimeout=12"
name="checkpoints/off-the-clock-naturalism-$1"
vault_url=$(git config --file .lfsconfig --get lfs.url)
branch=$(git branch --show-current)
ref="refs/tags/$name"
oid=$(git rev-parse "$name^{commit}")
git -c "remote.origin.lfsurl=$vault_url" -c "remote.origin.lfspushurl=$vault_url" lfs push origin "$name"
git push --atomic "${vault_url#file://}" "$oid:refs/heads/$branch" "$ref"
git -c "remote.origin.lfsurl=$vault_url" -c "remote.origin.lfspushurl=$vault_url" push --atomic origin "$oid:refs/heads/$branch" "$ref"
git ls-remote origin "$ref^{}" | grep "$oid"
