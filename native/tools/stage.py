"""Stages files for a commit while other people keep saving into the same folder.

    python tools/stage.py <list of paths, one a line, from the root of the repository> [tested copy]

`git add` reads the sizes of all files once and then takes half a minute for the big ones. A file that grew in the meantime went into commit
2f1dc86 cut off at its old length, five of them. This reads each file whole, looks again whether it changed meanwhile, and gives git the bytes.
With a tested copy (a mirror made by gd_copy.sh, in which the tests ran), code, shaders, scenes and data come from there: what is
committed is then what was tested, not what somebody typed a minute later."""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
root = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True, check=True).stdout.strip()
os.chdir(root)
paths = [l.strip() for l in open(sys.argv[1], encoding='utf8') if l.strip()]
copy = sys.argv[2] if len(sys.argv) > 2 else ''
me = re.compile(rb'(?i)users[/\\]+' + re.escape(os.environ.get('USERNAME', 'nobody').encode()) + rb'[/\\]')
TESTED = ('.gd', '.gdshader', '.gdshaderinc', '.tscn', '.tres', '.json', '.cfg', '.godot')


def whole(path):
    """The file's bytes. Reads again if somebody saved it meanwhile."""
    for _ in range(20):
        a = os.stat(path)
        with open(path, 'rb') as f:
            data = f.read()
        b = os.stat(path)
        if (a.st_size, a.st_mtime_ns) == (b.st_size, b.st_mtime_ns) and len(data) == b.st_size:
            return data
    raise SystemExit(path + ' is being written all the time')


def cut(path, data):
    """Why this cannot be the whole file, or ''. Knows the kinds that say themselves how long they are."""
    end = path.rsplit('.', 1)[-1]
    if end == 'glb' and int.from_bytes(data[8:12], 'little') != len(data):
        return 'its own length says otherwise'
    if end == 'png' and data[-8:-4] != b'IEND':
        return 'no end mark'
    if end == 'wav' and int.from_bytes(data[4:8], 'little') + 8 > len(data):
        return 'its own length says otherwise'
    if end in ('gd', 'gdshader', 'gdshaderinc', 'py', 'tscn') and data and not data.endswith(b'\n'):
        return 'it stops in the middle of a line'
    return ''


# Blender writes the last folder, and with it the name of the Windows account, into every file.
blends = [p for p in paths if p.endswith('.blend') and os.path.exists(p)]
if blends:
    py = os.environ.get('BLENDER_PYTHON', 'C:/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe')
    subprocess.run([py, HERE + '/clean_blend.py', *blends], check=True)

info, gone, other, wrong = [], [], 0, []
for p in paths:
    src = p
    if copy and p.startswith('native/') and p.endswith(TESTED):
        q = os.path.join(copy, p[len('native/'):])
        if os.path.exists(q):
            src = q
    if not os.path.exists(src):
        gone.append(p)
        continue
    data = whole(src)
    if src != p and os.path.exists(p) and whole(p) != data:
        other += 1
    why = cut(p, data) or ('the name of the Windows account is in it' if me.search(data) else '')
    if why:
        wrong.append('%s: %s' % (p, why))
        continue
    sha = subprocess.run(['git', 'hash-object', '-w', '--stdin', '--path', p], input=data, capture_output=True, check=True).stdout.decode().strip()
    was = subprocess.run(['git', 'ls-files', '-s', '--', p], capture_output=True, text=True).stdout.split()
    info.append('%s %s\t%s' % (was[0] if was else '100755' if p.endswith('.sh') else '100644', sha, p))
if wrong:
    raise SystemExit('Nothing staged:\n  ' + '\n  '.join(wrong))
subprocess.run(['git', 'update-index', '--add', '--index-info'], input='\n'.join(info).encode() + b'\n', check=True)
for p in gone:
    subprocess.run(['git', 'rm', '-q', '--cached', '--ignore-unmatch', '--', p], check=True)
print('%d staged, %d removed, %d taken from the tested copy although the folder is already further' % (len(info), len(gone), other))
