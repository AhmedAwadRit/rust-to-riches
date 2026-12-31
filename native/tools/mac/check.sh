#!/bin/bash
# Starts the app and lets the game check itself. Ends with 0 only when it finds nothing wrong.
#   check.sh <app> <folder for the result> <arm64 or x86_64> <seconds> [more for the engine, like --rendering-method gl_compatibility]
app="$1"; out="$2"; chip="$3"; most="$4"; shift 4; mkdir -p "$out"; bin="$(ls "$app/Contents/MacOS/"* | head -1)"
arch -"$chip" "$bin" --windowed --resolution 1280x720 "$@" -- --check "$out" > "$out/console.txt" 2>&1 &
p=$!; for i in $(seq 1 "$most"); do kill -0 $p 2>/dev/null || break; sleep 1; done
if kill -0 $p 2>/dev/null; then screencapture -x "$out/screen.png"; kill -9 $p; echo "still running after $most s" > "$out/ended.txt"; else wait $p; echo "ended with $? after $i s" > "$out/ended.txt"; fi
cat "$out/ended.txt" "$out/check.txt"; grep -q "all good" "$out/check.txt"
