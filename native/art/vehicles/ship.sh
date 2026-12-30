#!/usr/bin/env bash
# Builds the car and puts it into the game.   bash ship.sh [scale of the slimming tolerances] [bake] [more args for pico_build.py]
# "rest" skips Blender and repeats only what comes after it. With "bake" shade and masks are made again (minutes); needed after every change of painted panels, because the atlas moves with them.
set -e -o pipefail; here="$(cd "$(dirname "$0")" && pwd -W)"; cache="$(cygpath -m "$TEMP")/pico_cache"; scale="${1:-1}"; shift || true; bake=""; rest=""; [ "$1" = bake ] && { bake="--bake"; shift; }; [ "$1" = rest ] && { rest=1; bake=1; shift; }
[ -n "$rest" ] || bash "$here/../../tools/bl.sh" --factory-startup --python-exit-code 3 --python "$here/pico_build.py" -- $bake --glb "$@" 2>&1 | grep --line-buffered -v "^$\|INFO\|^Info\|^Blender\|^Read"
[ -n "$bake" ] && python "$here/make_masks.py"
python "$here/make_data.py"; mkdir -p "$here/../../assets/vehicles"; node "$here/slim.mjs" "$cache/pico_full.glb" "$cache/pico_slim.glb" "$scale"; node "$here/far.mjs" "$cache/pico_full.glb" "$cache/pico_far.glb"
# Godot lays the pictures of a glb next to it when it imports. They go along, so that a copy of the project has them at once.
for f in "$here"/textures/*.png; do t="$here/../../assets/vehicles/pico_$(basename "$f")"; cmp -s "$f" "$t" || cp "$f" "$t"; done
cp "$cache/pico_slim.glb" "$here/../../assets/vehicles/pico.glb"; cp "$cache/pico_far.glb" "$here/../../assets/vehicles/pico_far.glb"
for f in pico pico_far; do node "$here/../../tools/gltf/check.mjs" "$here/../../assets/vehicles/$f.glb" --kind car | grep -v "^ \+[0-9,]\+  \|^  [a-z_]\+  metal\|has a rotation" || true; done
