"""Puts the pictures inside a .glb next to it, named as Godot names them on import (<model>_<picture>.<ext>).

Godot writes them into the project it imports. A copy of the project that was made before never gets them, and its model then has no scene.
    python tools/unpack_glb.py assets/engines/v8.glb [more .glb]      says what it wrote; files that are the same already are left alone
"""
import json, os, struct, sys

def unpack(path):
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    g = json.loads(b[20:20 + n])
    body = b[20 + n + 8:]
    base = os.path.splitext(path)[0]
    new = 0
    for im in g.get('images', []):
        if 'bufferView' not in im:
            continue
        v = g['bufferViews'][im['bufferView']]
        data = body[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
        name = '%s_%s.%s' % (base, im['name'], 'jpg' if im['mimeType'] == 'image/jpeg' else 'png')
        if os.path.exists(name) and open(name, 'rb').read() == data:
            continue
        open(name, 'wb').write(data)
        new += 1
    print('%s: %d pictures, %d written' % (path, len(g.get('images', [])), new))

for p in sys.argv[1:]:
    unpack(p)
