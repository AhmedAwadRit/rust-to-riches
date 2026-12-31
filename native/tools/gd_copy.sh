#!/usr/bin/env bash
# Runs Godot on a private mirror of this project, so it never waits for the shared lock or disturbs anybody's import.
#   bash tools/gd_copy.sh <mirror folder> [--import first] <godot arguments>
# GD_KEEP=1 copies nothing: several tests in a row on one and the same state, while others go on exporting. GD_ALONE=1: the only window meanwhile.
# GD_RUN=<finished .exe>: starts that instead of the engine, as a player would, but still waits for a place.
# Only changed files are copied. Nothing comes back but .import files of new pictures and models: write results outside the mirror.
here="$(cd "$(dirname "$0")/.." && pwd)"; to="$1"; shift; godot="${GODOT:-$HOME/Tools/Godot-4.8/Godot_v4.8-stable_win64_console.exe}"; limit="${GD_TIMEOUT:-540}"
# The first copy takes the import cache along. After that the mirror keeps its own, or everything would be imported again each time.
mkdir -p "$to"; own=(); [ -d "$to/.godot/imported" ] && own=("$(cygpath -w "$here")\\.godot" "$(cygpath -w "$to")\\.godot")
[ -n "$GD_KEEP" ] || MSYS2_ARG_CONV_EXCL='*' robocopy "$(cygpath -w "$here")" "$(cygpath -w "$to")" /MIR /XD art docs build node_modules town_plan __pycache__ "${own[@]}" /XF '*.blend' '*.blend1' global_script_class_cache.cfg /NJH /NJS /NFL /NDL /NP /R:1 /W:1 > /dev/null
touch "$to/art.none"
if [ "$1" = "--import" ]; then shift; timeout -k 5 "$limit" "$godot" --path "$(cygpath -m "$to")" --headless --import > "$to/../import_$(basename "$to").log" 2>&1; [ $? -ge 124 ] && echo "gd_copy: the import ran out of time (GD_TIMEOUT). New assets may be missing." >&2; fi
# A new picture or model gets its .import file here first. The project needs it too: without it the next copy would delete it again, and
# the game would say "no resource loaders" for that file. Only finished ones go back, and nothing that is already there is touched.
[ -d "$to/assets" ] && ( cd "$to" && find assets play shaders ui vehicles -name '*.import' | while read -r i; do
  [ ! -e "$here/$i" ] && [ -e "$here/${i%.import}" ] && grep -q '^dest_files=' "$i" && cp "$i" "$here/$i" && echo "gd_copy: new $i"; done )
[ $# -eq 0 ] && exit 0
place=(); case " $* " in *" --headless "*) ;; *) [ -z "$GD_SHOW" ] && { export RTR_DEV=1; place=(--windowed --resolution "${GD_SIZE:-1280x720}" --position -6000,-6000); } ;; esac
# Two games at a time on this computer, everybody's mirrors together: each takes one to two gigabytes. The place knows who holds it,
# so one whose owner was killed is free at once (after 45 minutes if it never said who).
# Runs without a picture have two places of their own: they take long, and only the graphics card gets crowded.
places="1 2"; case " $* " in *" --headless "*) places="3 4" ;; esac
base="${TMPDIR:-/tmp}/rtr-godot"
take() { # take <places>: waits until one of them is free, and holds it as $slot
slot=""
while [ -z "$slot" ]; do
  for i in $1; do
    if [ -d "$base.$i" ]; then
      who=$(cat "$base.$i/pid" 2>/dev/null); age=$(( $(date +%s) - $(stat -c %Y "$base.$i" 2>/dev/null || date +%s) ))
      { [ -n "$who" ] && ! kill -0 "$who" 2>/dev/null; } || { [ -z "$who" ] && [ "$age" -gt 2700 ]; } && { rm -f "$base.$i/pid"; rmdir "$base.$i" 2>/dev/null; }
    fi
    mkdir "$base.$i" 2>/dev/null && { slot="$base.$i"; echo $$ > "$slot/pid"; break; }
  done
  [ -z "$slot" ] && sleep 3
done
held="$held $slot"
}
held=""; trap 'for h in $held; do rm -f "$h/pid"; rmdir "$h" 2>/dev/null; done' EXIT
# GD_ALONE=1: nobody else of us draws meanwhile. For measuring frame rates, and for telling whose fault a driver reset was.
if [ -n "$GD_ALONE" ]; then take 1; take 2; else take "$places"; fi
if [ -n "$GD_RUN" ]; then unset RTR_DEV; timeout -k 5 "$limit" "$GD_RUN" "$@"; exit $?; fi
timeout -k 5 "$limit" "$godot" --path "$(cygpath -m "$to")" "${place[@]}" "$@"
