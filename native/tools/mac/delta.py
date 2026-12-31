"""Sends only what changed in a new data file (.pck) of the game: 1.1 GB stay where they are, a few hundred KB travel.
   delta.py make <old.pck> <new.pck> <delta>      delta.py apply <old.pck> <delta> <new.pck>
The result of apply is the new file, byte for byte, and is checked against its SHA256."""
import hashlib, json, struct, sys, zlib


def entries(f):
    f.seek(0)
    magic, version = struct.unpack("<4sI", f.read(8))
    assert magic == b"GDPC" and version >= 3, "an unknown kind of data file: %s %d" % (magic, version)
    f.read(12)
    flags, base, where = struct.unpack("<IQQ", f.read(20))
    assert not flags & 1, "the list of files is encrypted"
    f.seek(where)
    out = []
    for _ in range(struct.unpack("<I", f.read(4))[0]):
        f.read(struct.unpack("<I", f.read(4))[0])
        at, size = struct.unpack("<QQ", f.read(16))
        md5 = f.read(16)
        f.read(4)
        out.append((at + (base if flags & 2 else 0), size, md5))
    return sorted(out)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(1 << 22):
            h.update(b)
    return h.hexdigest()


def make(old, new, delta):
    with open(old, "rb") as o, open(new, "rb") as n:
        known = {(md5, size): at for at, size, md5 in entries(o)}
        steps, fresh, pos = [], bytearray(), 0

        def add(upto):
            nonlocal pos
            if upto > pos:
                n.seek(pos)
                fresh.extend(n.read(upto - pos))
                if steps and steps[-1][0] < 0:
                    steps[-1][1] += upto - pos
                else:
                    steps.append([-1, upto - pos])
                pos = upto

        for at, size, md5 in entries(n):
            if at < pos or size == 0 or (md5, size) not in known:
                continue
            add(at)
            steps.append([known[(md5, size)], size])
            pos = at + size
        n.seek(0, 2)
        add(n.tell())
    head = json.dumps({"old": sha(old), "new": sha(new), "steps": steps}).encode()
    with open(delta, "wb") as d:
        for part in (zlib.compress(head, 9), zlib.compress(bytes(fresh), 9)):
            d.write(struct.pack("<Q", len(part)) + part)
    print("%d pieces stay, %d KB are new" % (sum(s[0] >= 0 for s in steps), len(fresh) // 1024))


def apply(old, delta, new):
    with open(delta, "rb") as d:
        head, fresh = (zlib.decompress(d.read(struct.unpack("<Q", d.read(8))[0])) for _ in range(2))
    head = json.loads(head)
    assert sha(old) == head["old"], "this change belongs to another data file"
    at = 0
    with open(old, "rb") as o, open(new, "wb") as n:
        for where, size in head["steps"]:
            if where < 0:
                n.write(fresh[at:at + size])
                at += size
            else:
                o.seek(where)
                n.write(o.read(size))
    assert sha(new) == head["new"], "the new data file did not come out right"
    print("the new data file is right, SHA256", head["new"])


{"make": make, "apply": apply}[sys.argv[1]](*sys.argv[2:])
