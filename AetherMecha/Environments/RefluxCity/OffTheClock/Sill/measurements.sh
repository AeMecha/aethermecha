#!/bin/bash
set -eu
scratch=$1
grep 'HOME_READY' "$scratch/verify.py.log" | tail -1
grep -E 'worst inset|pad contact|nearest arm points' "$scratch/solve"
grep -E '^pads |^Cut ' "$scratch/contacts"
grep '^Jacket' "$scratch/jacket"
grep -E '^(L|R) ' "$scratch/digits"
grep '^clearance' "$scratch/bounds"
cat "$scratch/checked"
grep '^Receive frame' "$scratch/pads"
