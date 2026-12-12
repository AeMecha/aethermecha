#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "$0")/studio-env.sh"
exec "$linux_tools/GenerateProjectFiles.sh" "-Project=$project" -Game -Engine -VSCode
