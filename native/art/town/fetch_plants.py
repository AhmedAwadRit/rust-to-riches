"""Leaf and grass pictures (CC0, Poly Haven) for the plant cards. Goes to <raw>/plants.   python -I fetch_plants.py <raw dir>"""
import json, os, sys, urllib.request
raw = os.path.join(sys.argv[1], 'plants'); os.makedirs(raw, exist_ok=True); H = {'User-Agent': 'game-asset-fetch/1.0'}
WANT = {'pine_tree_01': 'twig_', 'tree_small_02': 'leaves_', 'island_tree_02': 'leaves_', 'grass_medium_01': '', 'grass_medium_02': '', 'shrub_02': '', 'shrub_03': '', 'shrub_04': '', 'nettle_plant': '', 'dandelion_01': '', 'weed_plant_02': '', 'fern_02': '', 'periwinkle_plant': '', 'searsia_lucida': '', 'wild_rooibos_bush': ''}
def get(u):
    assert u.startswith(('https://api.polyhaven.com/', 'https://dl.polyhaven.org/')), u
    return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60).read()
for a, pre in WANT.items():
    d = json.loads(get('https://api.polyhaven.com/files/' + a))
    for role, keys in (('d', [pre + 'diff', 'Diffuse']), ('a', [pre + 'alpha', 'Alpha', 'opacity']), ('n', [pre + 'nor_gl', 'nor_gl']), ('y', ['dry_diff'])):
        k = next((k for k in keys if k in d), None)
        if not k: continue
        q = d[k]['1k']; e = 'png' if role == 'a' and 'png' in q else 'jpg' if 'jpg' in q else 'png'; f = os.path.join(raw, f'{a}_{role}.{e}')
        if not os.path.exists(f): open(f, 'wb').write(get(q[e]['url']))
    print(a)
