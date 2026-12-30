"""Downloads the CC0 texture sets the garage uses into a raw folder outside the repo, and writes their license lines.
python -I fetch_textures.py <raw_dir> <ASSET_LICENSES.md>   (run pack_textures.py afterwards)"""
import sys, os, json, io, zipfile, urllib.request, hashlib, datetime
RAW, LIC = sys.argv[1:3]
UA = {'User-Agent': 'asset-fetch/1.0'}
PH = {'garage_floor': '2k', 'dirty_concrete': '2k', 'concrete_floor_02': '2k', 'red_brick': '2k', 'asphalt_02': '2k', 'wood_table_worn': '1k', 'plywood': '1k',
      'weathered_planks': '1k', 'linoleum_brown': '1k'}
ACG = ['Metal055A', 'Metal046B', 'Rust004', 'Metal032', 'Cardboard004', 'Foil001', 'PaintedPlaster015', 'Fabric030', 'Fabric045', 'Leather026', 'Plastic013A', 'Rubber004',
       'OfficeCeiling001', 'SurfaceImperfections003', 'SurfaceImperfections012', 'SurfaceImperfections014', 'Scratches003', 'Fingerprints002', 'Rope001', 'Leaking004', 'Leaking008']
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
os.makedirs(RAW, exist_ok=True); lines = []; today = datetime.date.today().isoformat()
info = json.loads(get('https://api.polyhaven.com/assets?type=textures'))
for a, res in PH.items():
    d = f'{RAW}/{a}'; os.makedirs(d, exist_ok=True); files = json.loads(get(f'https://api.polyhaven.com/files/{a}'))
    for m, short in (('Diffuse', 'color'), ('nor_gl', 'normal'), ('Rough', 'rough'), ('AO', 'ao'), ('Displacement', 'height'), ('Metal', 'metal')):
        if m not in files or res not in files[m] or 'jpg' not in files[m][res]: continue
        f = files[m][res]['jpg']; fn = f'{d}/{short}.jpg'
        if not os.path.exists(fn):
            b = get(f['url']); assert hashlib.md5(b).hexdigest() == f['md5']; open(fn, 'wb').write(b)
    lines.append((a, 'https://polyhaven.com/a/' + a, ', '.join(info[a]['authors']), res)); print(a, os.listdir(d), info[a].get('dimensions'))
for a in ACG:
    d = f'{RAW}/{a}'; os.makedirs(d, exist_ok=True)
    if not os.listdir(d):
        z = None
        for kind in ('1K-JPG', '1K-PNG'):
            try: z = zipfile.ZipFile(io.BytesIO(get(f'https://ambientcg.com/get?file={a}_{kind}.zip'))); break
            except Exception as e: print(a, kind, e)
        for n in z.namelist():
            low = os.path.basename(n).lower(); ext = low.rsplit('.', 1)[-1]
            if ext not in ('jpg', 'png') or '_' not in low: continue
            for k, s in (('color', 'color'), ('normalgl', 'normal'), ('roughness', 'rough'), ('ambientocclusion', 'ao'), ('displacement', 'height'), ('metalness', 'metal'), ('opacity', 'opacity')):
                if low.rsplit('_', 1)[-1].startswith(k): open(f'{d}/{s}.{ext}', 'wb').write(z.read(n))
    lines.append((a, 'https://ambientcg.com/a/' + a, 'Lennart Demes (ambientCG)', '1k')); print(a, os.listdir(d))
json.dump(lines, open(f'{RAW}/lines.json', 'w'))
if not os.path.exists(LIC):
    open(LIC, 'w', encoding='utf8').write('# Outside files and their licenses\n\nEvery file that was not made for this game gets a line here the moment it is downloaded. Append only.\n\n'
        '| Asset | Source | Author | License | Date | Used as |\n|---|---|---|---|---|---|\n')
old = open(LIC, encoding='utf8').read()
with open(LIC, 'a', encoding='utf8', newline='\n') as f:
    for a, u, by, res in lines:
        if u + ' ' not in old: f.write(f'| {a} ({res}) | {u} | {by} | CC0 1.0 | {today} | `assets/materials/textures/`, repacked by `art/garage/pack_textures.py` |\n')
