#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "$0")/studio-env.sh"
exec "$linux_tools/Build.sh" AetherMechaEditor Linux Development "-Project=$project" -WaitMutex "$@"
