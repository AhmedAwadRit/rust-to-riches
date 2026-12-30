"""Tells Godot how to import our textures: compressed for the graphics card, with mipmaps, and never touching an alpha that carries data."""
import glob, os, sys


def stub(path, normal=False, best=True):
    p = path + ".import"
    if os.path.exists(p) and f"compress/normal_map={1 if normal else 2}" in open(p, encoding="utf8").read(): return
    open(p, "w", newline="\n").write(f'''[remap]

importer="texture"
type="CompressedTexture2D"

[params]

compress/mode=2
compress/high_quality={"true" if best and not normal else "false"}
compress/normal_map={1 if normal else 2}
mipmaps/generate=true
process/fix_alpha_border=false
detect_3d/compress_to=0
''')


def folder(d):
    for f in glob.glob(os.path.join(d, "*.png")) + glob.glob(os.path.join(d, "*.jpg")): stub(f, f.endswith("_n.png"))


if __name__ == "__main__": folder(sys.argv[1])
