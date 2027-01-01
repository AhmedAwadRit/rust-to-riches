"""Is everything imported? python tools/check_import.py <project folder>
A finished game crashes on what the development engine only reports, so this runs before the long export."""
import json, os, re, struct, sys

def pictures(path):
    """Names of the pictures inside a .glb as Godot writes them next to it. If one is missing there, the whole model has no scene."""
    with open(path, 'rb') as f:
        n = struct.unpack('<I', f.read(16)[12:16])[0]
        g = json.loads(f.read(4 + n)[4:])
    base = os.path.splitext(path)[0]
    return ['%s_%s.%s' % (base, i['name'], 'jpg' if i['mimeType'] == 'image/jpeg' else 'png') for i in g.get('images', []) if 'bufferView' in i]

root = sys.argv[1]; bad = []; n = 0
for d, ds, fs in os.walk(root):
    ds[:] = [x for x in ds if x not in ('.godot', 'art', 'docs', 'node_modules', 'build', 'town_plan') and not any(os.path.exists(os.path.join(d, x, y)) for y in ('.gdignore', 'project.godot'))] # a project inside the project is not ours
    for f in fs:
        p = os.path.join(d, f)
        if f.endswith('.glb'):
            for q in pictures(p):
                if not os.path.exists(q): bad.append(os.path.relpath(p, root) + ': its picture ' + os.path.basename(q) + ' is not next to it (python tools/unpack_glb.py)')
        if f.endswith('.import'):
            n += 1; t = open(p, encoding='utf8', errors='replace').read(); rel = os.path.relpath(p, root)
            if not os.path.exists(p[:-7]): continue
            if 'valid=false' in t: bad.append(rel + ': the import failed'); continue
            m = re.search(r'dest_files=\[(.*?)\]', t, re.S)
            if not m and 'importer="keep"' not in t and 'importer="skip"' not in t: bad.append(rel + ': never finished importing'); continue
            for q in re.findall(r'"res://([^"]+)"', m[1] if m else ''):
                if not os.path.isfile(os.path.join(root, q)) or not os.path.getsize(os.path.join(root, q)): bad.append(rel + ': ' + q + ' is not there')
        elif f.lower().endswith(('.glb', '.png', '.jpg', '.wav', '.ogg', '.ttf', '.otf', '.svg', '.exr', '.hdr')) and not os.path.exists(p + '.import'):
            bad.append(os.path.relpath(p, root) + ': never imported')
print(f'{n} imports, {len(bad)} wrong'); print('\n'.join(bad[:40])); sys.exit(1 if bad else 0)
