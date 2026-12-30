#!/usr/bin/env bash
# Gives the shared project the finished import of a private mirror (tools/gd_copy.sh), so nobody has to import everything again.
#   bash tools/gd_share.sh <mirror folder>      Run it only after an import in the mirror that came to its end.
here="$(cd "$(dirname "$0")/.." && pwd)"; m="$1"; lock="${TMPDIR:-/tmp}/rtr-godot.lock"
[ -f "$m/.godot/editor/filesystem_cache10" ] || { echo "no finished import in $m"; exit 1; }
until mkdir "$lock" 2>/dev/null; do
  age=$(( $(date +%s) - $(stat -c %Y "$lock" 2>/dev/null || date +%s) )); [ "$age" -gt 620 ] && rmdir "$lock" 2>/dev/null; sleep 1
done
me=$$; ( while kill -0 "$me" 2>/dev/null && [ -d "$lock" ]; do touch "$lock"; sleep 60; done ) > /dev/null 2>&1 &
beat=$!; trap 'kill "$beat" 2>/dev/null; rmdir "$lock" 2>/dev/null' EXIT
from="$(cygpath -w "$m")"; to="$(cygpath -w "$here")"
MSYS2_ARG_CONV_EXCL='*' robocopy "$from\\.godot" "$to\\.godot" /E /XD exported shader_cache /XF '*.tmp' global_script_class_cache.cfg /NJH /NFL /NDL /NP /R:1 /W:1 | grep -E "Files|Bytes"
# Settings somebody chose for an import stay theirs: only files the shared project does not have yet come over.
MSYS2_ARG_CONV_EXCL='*' robocopy "$from" "$to" '*.import' /S /XC /XN /XO /XD .godot /NJH /NFL /NDL /NP /R:1 /W:1 | grep -E "Files"
