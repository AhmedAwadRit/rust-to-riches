"""Makes every picture used in the 3D world compressed on the graphics card, with mipmaps.
   python tools/compress_textures.py [--check]
Godot leaves pictures from .glb files uncompressed until the editor sees them on a model, which never happens when we import without a window.
Cars and engines also get vehicles/model_import.gd, which works out their collision shapes while importing.
"""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent
check = '--check' in sys.argv
SKIP = ('ui/', 'fonts', 'assets/icons', 'assets/audio', 'assets/ui')
n = 0
for f in (root / 'assets').rglob('*.import'):
    p = f.relative_to(root).as_posix()
    if any(s in p for s in SKIP):
        continue
    s = f.read_text(encoding='utf8')
    if 'importer="texture"' not in s:
        continue
    t = re.sub(r'compress/mode=\d', 'compress/mode=2', s)
    t = re.sub(r'mipmaps/generate=false', 'mipmaps/generate=true', t)
    t = re.sub(r'detect_3d/compress_to=\d', 'detect_3d/compress_to=0', t)
    if 'normal' in f.name or f.name.endswith('_n.png.import'):
        t = re.sub(r'compress/normal_map=\d', 'compress/normal_map=1', t)
    if '_masks' in f.name: # four pictures in one: they must not bleed into each other
        t = re.sub(r'compress/high_quality=false', 'compress/high_quality=true', t)
    if t != s:
        n += 1
        print(('would change ' if check else 'changed ') + p)
        if not check:
            f.write_text(t, encoding='utf8', newline='\n')
models = [f for d in ('vehicles', 'engines') for f in (root / 'assets' / d).glob('*.glb.import') if not f.name.endswith('_far.glb.import') and f.name != 'tools.glb.import']
for f in models:
    s = f.read_text(encoding='utf8')
    t = s.replace('import_script/path=""', 'import_script/path="res://vehicles/model_import.gd"')
    if t != s:
        n += 1
        print(('would change ' if check else 'changed ') + f.relative_to(root).as_posix())
        if not check:
            f.write_text(t, encoding='utf8', newline='\n')
print(n, 'files')
sys.exit(1 if check and n else 0)
