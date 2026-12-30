#!/usr/bin/env bash
# Runs Godot on this project, one at a time: two imports at once break the cache.
# Windows open off screen and never change the display, so nobody's desktop is taken over. GD_SHOW=1 shows them.
here="$(cd "$(dirname "$0")/.." && pwd)"; godot="${GODOT:-$HOME/Tools/Godot-4.8/Godot_v4.8-stable_win64_console.exe}"
lock="${TMPDIR:-/tmp}/rtr-godot.lock"; limit="${GD_TIMEOUT:-540}"
until mkdir "$lock" 2>/dev/null; do
  age=$(( $(date +%s) - $(stat -c %Y "$lock" 2>/dev/null || date +%s) )); [ "$age" -gt 620 ] && rmdir "$lock" 2>/dev/null; sleep 1
done
# Whoever holds the lock says so every minute, so a long import is not taken for a dead one.
me=$$; ( while kill -0 "$me" 2>/dev/null && [ -d "$lock" ]; do touch "$lock"; sleep 60; done ) > /dev/null 2>&1 &
beat=$!; trap 'kill "$beat" 2>/dev/null; rmdir "$lock" 2>/dev/null' EXIT
place=(); case " $* " in *" --headless "*) ;; *) [ -z "$GD_SHOW" ] && { export RTR_DEV=1; place=(--windowed --resolution 1280x720 --position -6000,-6000); } ;; esac
timeout -k 5 "$limit" "$godot" --path "$here" "${place[@]}" "$@"
