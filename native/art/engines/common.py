"""Shared shop practice: which holes a part gets, how a casting is cast, milled, drilled and deburred."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import numpy as np
from lib import geo as G, sdf as S, store
from lib.sdf import Sdf, box, cyl, ext, rev, tube, torus, sphere, placed, mirror, unit
from lib.geo import (Piece, join, lathe, extrude, sweep, boolean, solid, tidy, cast_normals, drill, spotface, slab, rect, circle, hull,
                     round_poly, ears, spline, shade, shell, text, offset_poly, ccw, decimate, polys)
import importlib
L = importlib.import_module('layout' if store.ENGINE == 'i4' else 'layout_' + store.ENGINE)
sys.modules['layout'] = L
TWIN = getattr(L, 'TWIN', {})         # parts that are another part turned: {name: (source, rows of the turn, shift)}

X, Y, Z = np.eye(3)
V = lambda *a: np.array(a, float)


def parts():
    """Every part of the engine that has been built, twins included."""
    al = [n for n in store.names() if not n.startswith(('m_', 'tool_', 'socket_', 'fault_', 'dress_'))]
    return sorted(al + [n for n, t in TWIN.items() if t[0] in al])


def piece(n, lean=False):
    """A part where it sits in the engine, also when it is the twin of another one."""
    if n not in TWIN:
        return store.load(n, lean)
    src, m, t = TWIN[n]
    p = store.load(src, lean)
    q = Piece(p.v @ m + t, p.t, p.m, None if p.n is None else p.n @ m, p.uv)
    q.o, q.c = p.o @ m + t, p.c
    return q


LIGHT = getattr(L, 'LIGHT', False)     # an engine with twice the bolts: rounder holes than these nobody can tell apart


def drill(p, d, r, depth, ch=0.5, out=30, mat='g_alloy', tip=True, segs=14):
    """lib/geo.drill; black inside and LIGHT: a pointed pit, it looks like a hole and has no bottom to pay for."""
    if LIGHT and mat == 'g_black':
        return lathe([(0, -depth - 2), (r, 0), (r, out), (0, out)], p, d, segs, mat)
    return G.drill(p, d, r, depth, ch, out, mat, tip, segs)


def clears(part, mill='g_alloy', spot=None, extra=.45, skip=(), segs=8 if LIGHT else 12, F=None):
    """Clearance holes and spot faces of the fasteners that pass through a part. spot: washer clearance added to the flange. F: the fasteners, if not all."""
    out = []
    for f in L.F if F is None else F:
        if part in f.thru and not f.own and f.M and f.kind in ('bolt', 'nut') and f.id not in skip:
            first = f.thru[0] == part
            depth = 60 if f.kind == 'nut' else f.L + 5
            if first:
                out.append(drill(f.seat, f.d, f.M / 2 + extra, depth, 0, 25, mill, tip=False, segs=segs))
                if spot is not None:
                    out.append(spotface(f.seat, f.d, head_r(f) + spot, 22, mill, segs=12 if LIGHT else 16))
            else:
                out.append(drill(f.seat, f.d, f.M / 2 + extra, depth, 0, 25, mill, tip=False, segs=segs))
    return out


def head_r(f):
    return {8: 5.4, 10: 7, 12: 8.2, 13: 9, 14: 9.2, 17: 11, 19: 12.5, 21: 13, 22: 15}.get(f.hex, 6)


def taps(part, off, mill='g_black', extra=3, segs=7 if LIGHT else 10, skip=(), F=None):
    """Tapped holes. off: distance from the bolt's seat to this part's surface, by owner of the bolt (prefix match)."""
    out = []
    for f in L.F if F is None else F:
        if f.into != part or f.kind != 'bolt' or f.id in skip:
            continue
        o = next((v for k, v in off.items() if f.part.startswith(k)), None)
        if o is None:
            print('   no tap offset for', f.id); continue
        o = o(f) if callable(o) else o
        out.append(drill(f.seat - f.d * o, f.d, f.M / 2 + .04, f.L - o + extra, 0, 25, mill, segs=segs))
    return out


def machine(name, sdf, cast, cuts, h=1.6, tris=6000, add=(), rough=3.0, angle=32):
    """cast -> mill and drill -> thin out -> normals. cuts: list of lists, applied in order. tris: triangles of the machined casting."""
    t0 = time.time()
    p = solid(sdf, cast, h, int(tris * rough), normals=False)
    n0, t1 = len(p), time.time()
    for c in cuts:
        if len(c):
            p = boolean(p, c)
    n1, t2 = len(p), time.time()
    p = tidy(p, tris, angle=angle)
    cast_normals(p, sdf, [cast])
    print(f'   cast {n0} in {t1 - t0:.0f} s, machined {n1} in {t2 - t1:.0f} s, kept {len(p)}')
    return join(p, *add) if len(add) else p
