#!/usr/bin/env bash
# Builds the finished game and proves that it runs.
#   bash tools/make_exe.sh <mirror folder> <output folder>
# Leaves RustToRiches.exe, RustToRiches.pck and check/ (check.txt and pictures) in the output folder. Exit code 0 means the self-check found nothing wrong.
here="$(cd "$(dirname "$0")/.." && pwd)"; m="$1"; out="$2"; godot="${GODOT:-$HOME/Tools/Godot-4.8/Godot_v4.8-stable_win64_console.exe}"
mkdir -p "$out" && out="$(cd "$out" && pwd)" || exit 1 # the logs go next to it, from the first step on. The engine works in another folder, so the whole path
# Twice: importing a model writes its pictures out as files, and those are only imported the next time.
GD_TIMEOUT="${GD_TIMEOUT:-2400}" bash "$here/tools/gd_copy.sh" "$m" --import
GD_TIMEOUT="${GD_TIMEOUT:-2400}" bash "$here/tools/gd_copy.sh" "$m" --import --headless -s res://tests/play/compile.gd > "$out/../compile.log" 2>&1
grep "files," "$out/../compile.log"; grep -q ", 0 do not load" "$out/../compile.log" || { grep -A3 "ERROR" "$out/../compile.log" | head -30; exit 1; }
python "$here/tools/check_import.py" "$m" || exit 1
rm -f "$out"/RustToRiches.*
# Not headless: the export also translates the shaders for Direct3D 12, and that only works while the engine draws. Without it a player's PC has to
# do that at the first start.
GD_KEEP=1 GD_TIMEOUT="${GD_TIMEOUT:-2400}" bash "$here/tools/gd_copy.sh" "$m" --export-release "Windows" "$(cygpath -m "$out")/RustToRiches.exe" > "$out/../export.log" 2>&1
grep -i "shader baker\|Unable to\|Failed to compile" "$out/../export.log" | head -5
[ -s "$out/RustToRiches.pck" ] || { grep -A3 "ERROR" "$out/../export.log" | head -30; exit 1; }
ls -la "$out" | grep Rust
rm -rf "$out/check"; mkdir -p "$out/check"
GD_KEEP=1 GD_ALONE=1 GD_TIMEOUT=900 GD_RUN="$out/RustToRiches.exe" bash "$here/tools/gd_copy.sh" "$m" --windowed --resolution 1600x900 -- --check "$(cygpath -m "$out/check")" > "$out/check/console.txt" 2>&1; echo "the game ended with $?"
cat "$out/check/check.txt"; grep -c "ERROR" "$out/check/console.txt"
grep -q "all good" "$out/check/check.txt"
