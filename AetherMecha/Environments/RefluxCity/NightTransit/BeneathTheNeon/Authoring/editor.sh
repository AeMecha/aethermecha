#!/bin/bash
set -eu
cd "$(dirname "$0")"
tag=$(basename "$1" .py)
ed=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
"$ed" /mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject "-ExecutePythonScript=$PWD/$1" -NullRHI -nosound -unattended -nop4 "-abslog=/tmp/beneathneon/$tag.log" >/tmp/beneathneon/$tag.stdout 2>&1
