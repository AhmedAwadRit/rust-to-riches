"""Is everything imported? python tools/check_import.py <project folder>
A finished game crashes on what the development engine only reports, so this runs before the long export."""
import os, re, sys
root = sys.argv[1]; bad = []; n = 0
for d, ds, fs in os.walk(root):
    ds[:] = [x for x in ds if x not in ('.godot', 'art', 'docs', 'node_modules', 'build', 'town_plan') and not os.path.exists(os.path.join(d, x, '.gdignore'))]
    for f in fs:
        p = os.path.join(d, f)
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
