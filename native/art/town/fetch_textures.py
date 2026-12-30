"""Downloads the CC0 texture sets the town uses into a raw folder outside the repo, and writes their license lines.
python -I fetch_textures.py <raw_dir> <ASSET_LICENSES.md>   (then pack_textures.py)"""
import sys, os, json, urllib.request, hashlib, datetime
RAW, LIC = sys.argv[1:3]
UA = {'User-Agent': 'game-asset-fetch/1.0'}
PH = {'worn_asphalt': '1k', 'asphalt_04': '2k', 'cobblestone_embedded_asphalt': '1k', 'concrete_pavement': '1k', 'gravel_floor_02': '1k', 'leafy_grass': '1k', 'sparse_grass': '1k',
      'withered_grass': '1k', 'park_dirt': '1k', 'ganges_river_pebbles': '1k', 'forest_leaves_02': '1k', 'rock_face_03': '1k', 'gravel_concrete_03': '1k',
      'white_planks_clean': '1k', 'painted_plaster_wall': '1k', 'white_stucco': '1k', 'rusty_metal_02': '1k', 'rusty_painted_metal': '1k', 'roof_slates_02': '1k', 'grey_roof_tiles_02': '1k',
      'stone_wall_04': '1k', 'rock_wall_08': '1k', 'large_sandstone_blocks': '1k', 'concrete_pavers_02': '1k', 'weathered_brown_planks': '1k', 'wooden_rough_planks': '1k', 'pine_bark': '1k',
      'concrete_wall_006': '1k', 'gravel_road': '1k'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
os.makedirs(RAW, exist_ok=True); lines = []; today = datetime.date.today().isoformat()
info = json.loads(get('https://api.polyhaven.com/assets?type=textures'))
for a, res in PH.items():
    if a not in info: print('missing', a); continue
    d = f'{RAW}/{a}'; os.makedirs(d, exist_ok=True); files = json.loads(get(f'https://api.polyhaven.com/files/{a}'))
    for m, short in (('Diffuse', 'color'), ('nor_gl', 'normal'), ('Rough', 'rough'), ('AO', 'ao'), ('Displacement', 'height')):
        if m not in files or res not in files[m] or 'jpg' not in files[m][res]: continue
        f = files[m][res]['jpg']; fn = f'{d}/{short}.jpg'
        if not os.path.exists(fn):
            b = get(f['url']); assert hashlib.md5(b).hexdigest() == f['md5']; open(fn, 'wb').write(b)
    lines.append((a, 'https://polyhaven.com/a/' + a, ', '.join(info[a]['authors']), res)); print(a, len(os.listdir(d)), info[a].get('dimensions')[0])
old = open(LIC, encoding='utf8').read()
with open(LIC, 'a', encoding='utf8', newline='\n') as f:
    for a, u, by, res in lines:
        if u + ' ' not in old: f.write(f'| {a} ({res}) | {u} | {by} | CC0 1.0 | {today} | `assets/town/textures/`, repacked by `art/town/pack_textures.py` |\n')
