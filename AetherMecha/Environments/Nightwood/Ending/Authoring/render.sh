#!/usr/bin/env bash
# Nightwood and the littoral have different physical lighting rigs and fog profiles.
set -eu
here=$(cd -- "$(dirname -- "$0")" && pwd)
export CREDITS_MODE=${1:-Final}
case "$CREDITS_MODE" in Final|Proof) ;; *) exit 2 ;; esac
export CREDITS_WORK=${CREDITS_WORK:-$(mktemp -d -t nightwood-credits-XXXXXXXX)}
w=$CREDITS_WORK
mkdir -p "$w"
echo "Rendering $CREDITS_MODE to $w"
e=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
p=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
b=/Game/AetherMecha/Environments/Nightwood/Ending
if [[ -z "${CREDITS_RESUME:-}" ]]; then
 touch "$w/start"
 "$e" "$p" "-ExecutePythonScript=$here/credits_reels.py" -NullRHI -nosound -unattended -nop4 "-abslog=$w/prepare.log" >"$w/prepare.out" 2>&1 || grep -q REELS_READY "$w/prepare.log"
 grep -q REELS_READY "$w/prepare.log"
fi
while read -r name start end level seq cfg;do
 if [[ -n "${CREDITS_ONLY:-}" && ! " $CREDITS_ONLY " =~ " $name " ]]; then continue;fi
 if [[ -f "$w/$name.done" ]]; then continue;fi
 for attempt in 1 2 3;do
  started=$(date --iso-8601=seconds)
  log="$w/$name-$attempt.log"
  "$e" "$p" "$b/$level" -game -RenderOffscreen -vulkan -windowed -resx=960 -resy=406 -ForceRes -nosound -nop4 -NoSplash -NoVSync -unattended -DPCVars=GroomCache.EnableStreaming=0,GeometryCache.OffloadUpdate=0 -ini:Engine:[SystemSettings]:r.Streaming.PoolSize=1800 "-LevelSequence=$b/Performance/$seq.$seq" "-MoviePipelineConfig=$b/Performance/RenderJobs/$cfg.$cfg" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$log" >"$w/$name-$attempt.out" 2>&1 &
  pid=$!
  while kill -0 "$pid" 2>/dev/null;do
   sleep 4
   if journalctl -k --since "$started" --no-pager | grep -F "pid=$pid," | grep -q 'Xid';then kill -KILL "$pid" 2>/dev/null || true;break;fi
  done
  wait "$pid" || true
  if grep -q 'Finished rendering last shot' "$log";then
   if [[ "$CREDITS_MODE" == Final ]]; then
    python3 - "$here" "$w/start" "$start" "$end" <<'PYFRAMES' || continue
from pathlib import Path
import sys
sys.path.insert(0,sys.argv[1])
from geography import ROOT
stamp=Path(sys.argv[2]).stat().st_mtime_ns
for f in range(int(sys.argv[3]),int(sys.argv[4])):
    item=ROOT/'FramesFinal'/f'{f:06}.jpeg'
    assert item.is_file() and item.stat().st_size>2000 and item.stat().st_mtime_ns>=stamp,item
PYFRAMES
   fi
   touch "$w/$name.done";break
  fi
 done
 test -f "$w/$name.done"
done < "$w/reels"
if [[ -z "${CREDITS_ONLY:-}" && "$CREDITS_MODE" == Final ]];then
 python3 - "$here" "$w/start" <<'PY'
from pathlib import Path
import sys
sys.path.insert(0,sys.argv[1])
from geography import ROOT,N
stamp=Path(sys.argv[2]).stat().st_mtime_ns
assert all((ROOT/'FramesFinal'/f'{i:06}.jpeg').stat().st_mtime_ns>=stamp for i in range(N))
PY
 python3 "$here/finish.py" "$w"
fi
