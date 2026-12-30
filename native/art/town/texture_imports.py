"""How Godot has to read the town's textures: compressed for the graphics card, with mip levels. Run after painting a new sheet."""
import os, re
T = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'town', 'textures'))
W = {'noise.png': dict(q=1), 'waves_n.png': dict(n=1), 'signs.png': dict(q=1), 'decals.png': dict(q=1), 'leaves_a.png': dict(q=1, a=1), 'leaves_n.png': dict(n=1)}
for f, o in W.items():
    if not os.path.exists(os.path.join(T, f)): continue
    p = os.path.join(T, f + '.import'); want = {'compress/mode': '2', 'compress/high_quality': 'true' if o.get('q') else 'false', 'compress/normal_map': '1' if o.get('n') else '2', 'mipmaps/generate': 'true', 'mipmaps/preserve_alpha_test_coverage': 'true' if o.get('a') else 'false', 'mipmaps/alpha_test_threshold': '0.42' if o.get('a') else '0.5', 'process/fix_alpha_border': 'true', 'detect_3d/compress_to': '0'}
    s = open(p, encoding='utf8').read() if os.path.exists(p) else f'[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://assets/town/textures/{f}"\n\n[params]\n\n'
    for k, v in want.items(): s = re.sub(r'(?m)^' + re.escape(k) + '=.*$', k + '=' + v, s) if re.search(r'(?m)^' + re.escape(k) + '=', s) else s.rstrip('\n') + f'\n{k}={v}\n'
    open(p, 'w', encoding='utf8', newline='\n').write(s)
print('imports ok')
