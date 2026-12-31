#!/bin/bash
# Puts the Mac app together: the engine's official Mac program, wrapped and named by the engine itself, and the data of the game.
#   app.sh <data .pck> <output folder>
set -e
here="$(cd "$(dirname "$0")" && pwd)"; pck="$1"; out="$2"; G=https://github.com/godotengine/godot/releases/download/4.8-stable
mkdir -p "$out" ~/engine; cd ~/engine
curl -sLO $G/SHA512-SUMS.txt; E=Godot_v4.8-stable_macos.$(uname -m).zip; curl -sLO $G/$E; curl -sLO $G/Godot_v4.8-stable_export_templates.tpz
grep -E " ($E|Godot_v4.8-stable_export_templates.tpz)$" SHA512-SUMS.txt | shasum -a 512 -c -
unzip -qo $E
T=~/Library/Application\ Support/Godot/export_templates/4.8.stable; mkdir -p "$T"
unzip -qjo Godot_v4.8-stable_export_templates.tpz templates/macos.zip templates/version.txt -d "$T"; rm Godot_v4.8-stable_export_templates.tpz
Godot.app/Contents/MacOS/Godot --headless --path "$here/shell" --import || true
Godot.app/Contents/MacOS/Godot --headless --path "$here/shell" --export-release macOS "$out/shell.zip"
cd "$out"; unzip -qo shell.zip; rm shell.zip; ls -la; app="$out/Rust to Riches.app"
find "$app" -type f | head -20; lipo -archs "$app/Contents/MacOS/"*
old="$(ls "$app/Contents/Resources/"*.pck)"; mv "$pck" "$old"
codesign --force --sign - "$app"; codesign --verify --verbose=2 "$app"
