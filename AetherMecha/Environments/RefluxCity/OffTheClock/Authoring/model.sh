#!/bin/bash
set -eu
cd "$(dirname "$0")"
blender -b --python-exit-code 1 -P fabricate_home.py
