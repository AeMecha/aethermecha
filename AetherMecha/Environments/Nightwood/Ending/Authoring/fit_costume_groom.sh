#!/usr/bin/env bash
# Refit the imported braid-free strand performance when costume geometry or staging changes.
set -eu
here=$(cd -- "$(dirname -- "$0")" && pwd)
src=$(dirname "$here")/Source
export DRAPE_WORK=${DRAPE_WORK:-$(mktemp -d -t lhaeira-costume-XXXXXXXX)}
mkdir -p "$DRAPE_WORK"
engine=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine
project=/mnt/MECHA/UnrealProjects/AetherMecha/AetherMecha.uproject
"$engine/Binaries/Linux/UnrealEditor-Cmd" "$project" "-ExecutePythonScript=$here/capture_costume.py" -NullRHI -nosound -unattended -nop4 >"$DRAPE_WORK/capture.log" 2>&1 || grep -q COLLIDERS_CAPTURED "$DRAPE_WORK/capture.log"
g++ -O3 -fPIC -shared "$here/costume_occupancy.cpp" -o "$DRAPE_WORK/occ.so"
builder="$here/../../../RefluxCity/OpeningDream/Authoring/Grooms/build_writer.sh"
sed 's/-std=c++17/-O3 -std=c++17/' "$builder" >"$DRAPE_WORK/build_writer.sh"
bash "$DRAPE_WORK/build_writer.sh" "$here/garment_drape.cpp" "$DRAPE_WORK/fit"
for take in Glade Walk Water Cliff Reach; do
    "${DRAPE_PYTHON:-/home/jasonr/development/ComfyUI/.venv/bin/python}" "$here/costume_field.py" "$take"
    wind=air
    if [[ "$take" == Water ]]; then wind=water;fi
    for layer in Mantle Wisps; do
        "$DRAPE_WORK/fit" "$src/TidalGuard$layer$wind.abc" "$src/Drape$take.sdf" "$src/Silk$take$layer.abc" "$take" "$layer"
    done
done
DRAPE_REFRESH=1 "$engine/Binaries/Linux/UnrealEditor-Cmd" "$project" "-ExecutePythonScript=$here/import_drape.py" -NullRHI -nosound -unattended -nop4 >"$DRAPE_WORK/import.log" 2>&1 || grep -q DRAPES_READY "$DRAPE_WORK/import.log"
grep -q DRAPES_READY "$DRAPE_WORK/import.log"


# Keep the approved dry silhouette and transfer only the long front locks to
# the animated outer surface. The back-float uses the water cache baked above.
g++ -O3 -fPIC -shared "$here/lock_surface.cpp" -o "$DRAPE_WORK/surface.so"
"${DRAPE_PYTHON:-/home/jasonr/development/ComfyUI/.venv/bin/python}" "$here/lock_surface.py"
bash "$DRAPE_WORK/build_writer.sh" "$here/front_lock_cache.cpp" "$DRAPE_WORK/front"
for layer in Mantle Wisps; do
    input="$src/TidalGuard${layer}air.abc"
    "$DRAPE_WORK/front" "$input" "$src/GR_CoastalLoose$layer.abc" restshape "$layer" -
    "$DRAPE_WORK/front" "$input" "$src/GR_CoastalLocks$layer.abc" shape "$layer" -
    "$DRAPE_WORK/front" "$input" "$src/LooseBreeze$layer.abc" rest "$layer" -
    for zone in Forest Dance Strand Tide Cliff Reaching Offshore Lawn; do
        "$DRAPE_WORK/front" "$input" "$src/Front$zone$layer.abc" fit "$layer" "$DRAPE_WORK/$zone.surface"
    done
done
DRAPE_REFRESH=1 "$engine/Binaries/Linux/UnrealEditor-Cmd" "$project" "-ExecutePythonScript=$here/import_front_locks.py" -NullRHI -nosound -unattended -nop4 >"$DRAPE_WORK/front_import.log" 2>&1 || grep -q FRONT_GROOMS_READY "$DRAPE_WORK/front_import.log"
grep -q FRONT_GROOMS_READY "$DRAPE_WORK/front_import.log"
