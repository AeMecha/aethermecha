#!/bin/bash
set -e
cd "$(dirname "$0")"
blender -b --factory-startup -t 6 --python-exit-code 1 -P tailor.py
