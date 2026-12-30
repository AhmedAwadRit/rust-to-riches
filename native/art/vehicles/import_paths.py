"""Lets the .import files of the cars' pictures name the file that Godot will write for their settings.
   python import_paths.py
Changing only compress/high_quality or compress/mode leaves the old path in them. A mirror then imports the picture under a new name, the next
copy of the project brings the old .import back, and the game shows the picture of an earlier export."""
import pathlib, re
n = 0
for f in (pathlib.Path(__file__).resolve().parents[2] / 'assets' / 'vehicles').glob('*.png.import'):
    s = f.read_text(encoding='utf8'); m = re.search(r'^path(\.\w+)?="(res://\.godot/imported/.+?-[0-9a-f]{32})(\.\w+)?\.ctex"$', s, re.M)
    if not m or 'compress/mode=2' not in s: continue
    x = '.bptc' if 'compress/high_quality=true' in s else '.s3tc'; t = s.replace(m[0], f'path{x}="{m[2]}{x}.ctex"')
    t = re.sub(r'metadata=\{.*?\}', 'metadata={\n"imported_formats": ["s3tc_bptc"],\n"vram_texture": true\n}', t, count=1, flags=re.S); t = re.sub(r'^dest_files=.*$', f'dest_files=["{m[2]}{x}.ctex"]', t, count=1, flags=re.M)
    if t != s: f.write_text(t, encoding='utf8', newline='\n'); n += 1
print(n, 'import files named anew')
