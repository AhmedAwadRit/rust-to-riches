"""Pack art/models for the web: textures become WebP, models are gzipped (as .glbz so no server unpacks them early)."""
import gzip, pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / 'art' / 'models', ROOT / 'public' / 'models'
OUT.mkdir(parents=True, exist_ok=True)
for old in OUT.iterdir():
    old.unlink()
total = 0
for f in sorted(SRC.iterdir()):
    if f.suffix == '.glb':
        out = OUT / (f.stem + '.glbz')
        out.write_bytes(gzip.compress(f.read_bytes(), 9, mtime=0))
    elif f.suffix == '.png':
        out = OUT / (f.stem + '.webp')
        Image.open(f).convert('RGB').save(out, 'WEBP', quality=90, method=6)
    else:
        continue
    total += out.stat().st_size
print(f'PACKED {len(list(OUT.iterdir()))} files, {total / 1e6:.2f} MB')
