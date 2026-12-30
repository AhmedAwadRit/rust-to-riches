#!/usr/bin/env bash
# Runs Godot on a private mirror of this project, so it never waits for the shared lock or disturbs anybody's import.
#   bash tools/gd_copy.sh <mirror folder> [--import first] <godot arguments>
# Only changed files are copied. Nothing comes back: write results outside the mirror.
here="$(cd "$(dirname "$0")/.." && pwd)"; to="$1"; shift; godot="${GODOT:-$HOME/Tools/Godot-4.8/Godot_v4.8-stable_win64_console.exe}"; limit="${GD_TIMEOUT:-540}"
mkdir -p "$to"; MSYS2_ARG_CONV_EXCL='*' robocopy "$(cygpath -w "$here")" "$(cygpath -w "$to")" /MIR /XD art docs node_modules town_plan __pycache__ /XF '*.blend' '*.blend1' global_script_class_cache.cfg /NJH /NJS /NFL /NDL /NP /R:1 /W:1 > /dev/null
touch "$to/art.none"
if [ "$1" = "--import" ]; then shift; timeout -k 5 "$limit" "$godot" --path "$(cygpath -m "$to")" --headless --import > "$to/../import_$(basename "$to").log" 2>&1; fi
[ $# -eq 0 ] && exit 0
place=(); case " $* " in *" --headless "*) ;; *) [ -z "$GD_SHOW" ] && { export RTR_DEV=1; place=(--windowed --resolution "${GD_SIZE:-1280x720}" --position -6000,-6000); } ;; esac
timeout -k 5 "$limit" "$godot" --path "$(cygpath -m "$to")" "${place[@]}" "$@"
