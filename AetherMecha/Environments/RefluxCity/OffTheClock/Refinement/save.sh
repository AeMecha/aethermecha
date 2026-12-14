#!/bin/bash
set -eu
cd /mnt/MECHA
export GIT_SSH_COMMAND="ssh -o BatchMode=yes -o ConnectTimeout=12"
name=off-the-clock-refinement-$1
git diff --cached --check
git commit -m "$2"
git tag -a "checkpoints/$name" -m "$2"
bash UnrealProjects/AetherMecha/Scripts/checkpoint.sh "$name"
