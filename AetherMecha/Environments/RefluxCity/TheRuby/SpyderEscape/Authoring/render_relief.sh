#!/usr/bin/env bash
set -eu
work="${1:?supply a render log directory}"
mkdir -p "$work"
nvroot=''
for file in /home/jasonr/.local/share/flatpak/runtime/org.freedesktop.Platform.GL.nvidia-*/x86_64/1.4/active/files/vulkan/icd.d/nvidia_icd.json; do
 if [[ -f "$file" ]]; then nvroot="$file"; break; fi
done
if nvidia-smi --query-gpu=driver_version --format=csv,noheader >/dev/null 2>&1 && [[ -f /usr/share/vulkan/icd.d/nvidia_icd.json ]]; then
 export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/nvidia_icd.json
elif [[ -n "$nvroot" ]]; then
 export VK_DRIVER_FILES="$nvroot"
 nvdir="${nvroot%/vulkan/icd.d/*}"
 export LD_LIBRARY_PATH="$nvdir/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi
editor=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
b=/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape
sequence=LS_Reflux_HoldLine
config=MRQ_LockNine1080
map=L_Reflux_PumpExchange
case "${2:-}" in
 --standalone) sequence=LS_LockNine_Standalone; config=MRQ_LockNine_Standalone1080 ;;
 --runner-market) sequence=LS_LockNine_Standalone; config=MRQ_RunnerMarket ;;
 --runner-crossing) config=MRQ_RunnerCrossing ;;
 --runner-silhouette) map=L_Ruby_PumpRun; sequence=LS_Spyder_PumpRun; config=MRQ_PumpRunSilhouette ;;
 --pursuit) map=L_Ruby_PumpRun; sequence=LS_Spyder_PumpRun; config=MRQ_PumpRun1080 ;;
esac
# The map's preview actor starts the standalone cut at BeginPlay. For the
# alternate edit it must yield camera control to MRQ, then regain autoplay.
if [[ "${2:-}" == "--runner-crossing" || "${2:-}" == "--runner-market" || -z "${2:-}" ]]; then
 here="$(cd "$(dirname "$0")" && pwd)"
 export RUNNER_PLAYBACK_STATE="$work/previous-autoplay"
 export RUNNER_PLAYBACK_STATE="$(realpath -m "$RUNNER_PLAYBACK_STATE")"
 exec 9>"${TMPDIR:-/tmp}/aethermecha-pump-exchange-render.lock"
 flock 9
 toggle_playback() {
  local mode="$1"
  local toggle_log="$(realpath -m "$work/playback-$mode.log")"
  RUNNER_PLAYBACK_MODE="$mode" "$editor" "$project" "-ExecutePythonScript=$here/render_exchange_playback.py" -NullRHI -unattended -nosound -nop4 -NoSplash "-abslog=$toggle_log" > /dev/null 2>&1 || true
  rg -q 'LogPython: LOCK NINE PLAYBACK READY' "$toggle_log"
 }
 trap 'if [[ -s "$RUNNER_PLAYBACK_STATE" ]]; then toggle_playback restore; fi' EXIT
 toggle_playback suspend
fi
"$editor" "$project" "$b/$map" -game -norenderthread -norhithread -DPCVars=GroomCache.EnableStreaming=0,GeometryCache.OffloadUpdate=0 -RenderOffscreen -vulkan -windowed -resx=960 -resy=540 -ForceRes -unattended -nosound -nop4 -NoSplash -NoVSync -notexturestreaming "-LevelSequence=$b/Edit/$sequence.$sequence" "-MoviePipelineConfig=$b/Edit/$config.$config" -MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor "-abslog=$work/render.log" >"$work/render.out" 2>&1 || rg -q 'Movie Pipeline completed' "$work/render.log"

