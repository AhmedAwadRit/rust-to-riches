#!/bin/bash
# Packs the app for handing out, with the read-me and all licenses.   package.sh <app> <folder with READ ME.txt and licenses> <the zip>
set -e
d="$(mktemp -d)/Rust to Riches for Mac"; mkdir -p "$d"; ditto "$1" "$d/$(basename "$1")"; cp "$2/READ ME.txt" "$d/"; cp -R "$2/licenses" "$d/"
rm -f "$3"; ditto -c -k --keepParent "$d" "$3"
t="$(mktemp -d)"; ditto -x -k "$3" "$t"; codesign --verify --verbose=2 "$t/Rust to Riches for Mac/$(basename "$1")"; ls -la "$t/Rust to Riches for Mac"; ls -la "$3"
