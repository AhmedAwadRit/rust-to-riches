"""Takes the name of the Windows account out of .blend files before they are published (Blender saves its last folder in every file).
   "<Blender>/5.2/python/bin/python.exe" tools/clean_blend.py <file.blend> ...
Same length, so nothing in the file moves. Needs the zstandard module, which Blender's own Python has."""
import io, os, re, sys
import zstandard

MAGIC = b'\x28\xb5\x2f\xfd'
me = re.compile(rb'(?i)(users[/\\]+)' + re.escape(os.environ.get('USERNAME', 'nobody').encode()) + rb'(?=[/\\])')
new = lambda m: m.group(1) + (b'local' * 9)[:len(m.group(0)) - len(m.group(1))]
for f in sys.argv[1:]:
    raw = open(f, 'rb').read(); packed = raw[:4] == MAGIC
    b = zstandard.ZstdDecompressor().stream_reader(io.BytesIO(raw), read_across_frames=True).read() if packed else raw
    k, n = me.subn(new, b)
    if n:
        assert len(k) == len(b)
        open(f + '.tmp', 'wb').write(zstandard.ZstdCompressor(level=9).compress(k) if packed else k)
        os.replace(f + '.tmp', f)
        print(f, n)
