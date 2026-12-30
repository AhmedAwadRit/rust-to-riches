"""Builds props into assets/garage/props/.   blender --background --factory-startup --python build_props.py [-- name ...]"""
import sys, os, time, traceback; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import importlib
mods = [importlib.import_module(m) for m in ('props_workshop', 'props_office', 'props_yard') if os.path.exists(f'{HERE}/{m}.py')]
only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; tot = 0; bad = []
for mod in mods:
    done = 0
    for f in mod.ALL:
        n = f.__name__.rstrip('_')
        if only and n not in only and mod.__name__ not in only: continue
        reset(); t = time.time()
        try: o = f(); tot += export(o, f'{OUT}/props/{n}.glb'); bpy.data.orphans_purge(); save('props/' + n) if os.makedirs(HERE + '/blend/props', exist_ok=True) is None else 0; print(f'   {n} {time.time() - t:.1f}s')
        except Exception as e: bad.append(n); print('FAILED', n); traceback.print_exc(limit=-3)
print('PROPS TOTAL', tot, 'failed', bad)
