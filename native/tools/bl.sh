#!/usr/bin/env bash
# Runs Blender in the background without starving everybody else: three at a time, five threads each, below normal priority.
#   bash tools/bl.sh --factory-startup --python art/engines/build.py -- i4
# BL_THREADS changes the threads. BL_NORMAL=1 runs at normal priority: ask the lead first, one run at a time. Slots of a run that died are freed after 30 minutes.
bl="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.2/blender.exe}"; base="${TMPDIR:-/tmp}/rtr-blender"; slot=""
while [ -z "$slot" ]; do
  for i in 1 2 3; do
    # One always gets through. The second and third wait until there is memory for them: a build takes one to two gigabytes.
    [ "$i" -gt 1 ] && [ "$(awk '/MemFree/ {print int($2 / 1024)}' /proc/meminfo)" -lt 1800 ] && continue
    age=$(( $(date +%s) - $(stat -c %Y "$base.$i" 2>/dev/null || date +%s) )); [ "$age" -gt 1800 ] && rmdir "$base.$i" 2>/dev/null
    mkdir "$base.$i" 2>/dev/null && { slot="$base.$i"; break; }
  done
  [ -z "$slot" ] && sleep 2
done
trap 'rmdir "$slot" 2>/dev/null' EXIT
"$bl" --background --threads "${BL_THREADS:-5}" --python-expr "import ctypes; k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p; k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), $([ -n "$BL_NORMAL" ] && echo 0x20 || echo 0x4000))" "$@"
