#!/usr/bin/env bash
# Builds a car and puts it into the game.   CAR=pico bash ship.sh [scale of the slimming tolerances] [bake] [more args for build.py]
# "rest" skips Blender and repeats only what comes after it. With "bake" shade and masks are made again (minutes); needed after every change of painted panels, because the atlas moves with them.
set -e -o pipefail; here="$(cd "$(dirname "$0")" && pwd -W)"; export CAR="${CAR:-pico}"; cache="${CAR_CACHE:-$(cygpath -m "$TEMP")/${CAR}_cache}"; assets="$here/../../assets/vehicles"; scale="${1:-1}"; shift || true; bake=""; rest=""; [ "$1" = bake ] && { bake="--bake"; shift; }; [ "$1" = rest ] && { rest=1; bake=1; shift; }
[ -n "$rest" ] || bash "$here/../../tools/bl.sh" --factory-startup --python-exit-code 3 --python "$here/build.py" -- $bake --glb "$@" 2>&1 | grep --line-buffered -v "^$\|INFO\|^Info\|^Blender\|^Read"
case " $* " in *" --blend "*) [ -n "$rest" ] || python "$here/../../tools/clean_blend.py" "$here/$CAR.blend";; esac          # Blender writes the folder of the Windows account into every file it saves
[ -n "$bake" ] && python "$here/make_masks.py"
python "$here/make_data.py"; mkdir -p "$assets"; node "$here/slim.mjs" "$cache/${CAR}_full.glb" "$cache/${CAR}_slim.glb" "$scale"; node "$here/far.mjs" "$cache/${CAR}_full.glb" "$cache/${CAR}_far.glb"
# Godot lays the pictures of a glb next to it when it imports. They go along, so that a copy of the project has them at once.
for f in "$here"/textures/*.png "$here"/textures/$CAR/*.png; do [ -f "$f" ] || continue; t="$assets/${CAR}_$(basename "$f")"; cmp -s "$f" "$t" || cp "$f" "$t"; done
cp "$cache/${CAR}_slim.glb" "$assets/$CAR.glb"; cp "$cache/${CAR}_far.glb" "$assets/${CAR}_far.glb"; cp "$cache/${CAR}_far_far_trim.png" "$assets/${CAR}_far_far_trim.png"
for f in $CAR ${CAR}_far; do node "$here/../../tools/gltf/check.mjs" "$assets/$f.glb" --kind car | grep -v "^ \+[0-9,]\+  \|^  [a-z_]\+  metal\|has a rotation" || true; done
[ -f "$assets/${CAR}_ao.png.import" ] && sed -i "s/compress\/high_quality=false/compress\/high_quality=true/" "$assets/${CAR}_ao.png.import"      # the simple packing puts blocks of two centimeters into the shade
python "$here/../../tools/compress_textures.py" | tail -1          # pictures without small copies glitter in the distance
python "$here/import_paths.py"
