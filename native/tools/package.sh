#!/usr/bin/env bash
# Packs the finished game for handing out.
#   bash tools/package.sh <folder with RustToRiches.exe and .pck> <version, like demo-0.2> <folder for the zip>
# Refuses a game that did not pass its own check (check/check.txt, written by tools/make_exe.sh).
here="$(cd "$(dirname "$0")/.." && pwd)"; from="$1"; v="$2"; out="$3"
grep -q "all good" "$from/check/check.txt" || { echo "This game has not passed its check: $from/check/check.txt"; exit 1; }
d="$out/Rust to Riches"; z="$out/RustToRiches-$v-windows.zip"
rm -rf "$d" "$z"; mkdir -p "$d/licenses"
cp "$from/RustToRiches.exe" "$from/RustToRiches.pck" "$d/" || exit 1
cp "$here/tools/package/READ ME.txt" "$d/"
cp "$here/tools/package/Godot Engine.txt" "$here"/assets/ui/fonts/OFL-*.txt "$d/licenses/"
cp "$here/docs/ASSET_LICENSES.md" "$d/licenses/Pictures, models and fonts.md"
( cd "$out" && python - "$(basename "$d")" "$(basename "$z")" <<'P'
import os, sys, zipfile
folder, name = sys.argv[1:]
with zipfile.ZipFile(name, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for at, _, files in os.walk(folder):
        for f in files:
            z.write(os.path.join(at, f))
with zipfile.ZipFile(name) as z:
    assert z.testzip() is None
    print(len(z.namelist()), 'files,', os.path.getsize(name) // 1000000, 'MB')
P
) || exit 1
rm -rf "$d"; sha256sum "$z"
