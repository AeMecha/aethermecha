set -eu
raw=/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Nightglass
script=$1
shift
if ! bash run.sh "$script"; then
  grep -q "LogPython: WARMTH_READY" "$raw/$script.log" && ! grep -q "LogPython: Error:" "$raw/$script.log" || exit 1
  echo "Authoring process exited abnormally after saving. Check packages with verify.py."
fi
python3 mrq.py "$@"
