"""Writes docs/ASSET_INVENTORY.md from what is really in assets/: python tools/inventory.py"""
import json, os, struct, collections
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = {"audio": ("art/audio", "calculated in Python: every sound is a formula, no recordings"), "engines": ("art/engines", "modeled in Blender by script"), "garage": ("art/garage", "modeled in Blender by script"),
          "materials": ("art/garage, shaders/", "textures made in Python, materials for Godot"), "people": ("art/people", "modeled in Blender by script"), "props": ("art/garage", "modeled in Blender by script"),
          "town": ("art/town", "modeled in Blender by script"), "ui": ("art/ui", "drawn as SVG; fonts from Google Fonts, see ASSET_LICENSES"), "vehicles": ("art/vehicles", "modeled in Blender by script")}

def glb(path):
    """triangles, surfaces, named nodes"""
    try:
        b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; g = json.loads(b[20:20 + n])
        t = s = 0
        for node in g.get("nodes", []):
            if "mesh" in node:
                for p in g["meshes"][node["mesh"]]["primitives"]:
                    s += 1; t += g["accessors"][p["indices"] if "indices" in p else p["attributes"]["POSITION"]]["count"] // 3
        return t, s, len(g.get("nodes", []))
    except Exception as e:
        return None

out = ["# Asset inventory", "", "Written by `python tools/inventory.py` from what is in `assets/`. Everything was made for this game; what came from outside is in [ASSET_LICENSES.md](ASSET_LICENSES.md).", "",
       "| Folder | Files | Size | Made in | How |", "|---|---:|---:|---|---|"]
models = []
for d in sorted(os.listdir(HERE + "/assets")):
    root = f"{HERE}/assets/{d}"
    if not os.path.isdir(root): continue
    n = size = 0
    for p, _, fs in os.walk(root):
        for f in fs:
            if f.endswith((".import", ".uid")): continue
            n += 1; size += os.path.getsize(f"{p}/{f}")
            if f.endswith(".glb"):
                g = glb(f"{p}/{f}")
                if g: models.append((os.path.relpath(f"{p}/{f}", HERE + "/assets").replace("\\", "/"), *g, os.path.getsize(f"{p}/{f}")))
    a, b = SOURCE.get(d, ("", ""))
    out.append(f"| `assets/{d}` | {n} | {size / 1e6:.1f} MB | {a and f'`{a}`'} | {b} |")
out += ["", "## Models", "", "| Model | Triangles | Surfaces | Named parts | Size |", "|---|---:|---:|---:|---:|"]
for m in models:
    out.append(f"| `{m[0]}` | {m[1]:,} | {m[2]} | {m[3]} | {m[4] / 1e6:.1f} MB |")
out += ["", f"{len(models)} models. Triangles count every placed copy.", ""]
open(HERE + "/docs/ASSET_INVENTORY.md", "w", encoding="utf8", newline="\n").write("\n".join(out))
print(len(models), "models")
