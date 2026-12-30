"""Gray stand-ins with the right size, roof and place for every building that is not finished yet."""
from plan import *
from tk import Mesh
def mass(p, b, M, boxes, occ):
    w, d, h = b['size']; x, z = b['center']; f = p['floor']; r = b['rotation'] % 180; low = b['name'] in ('canopy',) or b.get('open')
    if low: M.mat('render', '#8C8E90'); M.box(x - w / 2, f + h - .5, z - d / 2, x + w / 2, f + h, z + d / 2, .02); [M.box(x + sx * (w / 2 - .4) - .15, f, z + sz * (d / 2 - .4) - .15, x + sx * (w / 2 - .4) + .15, f + h - .5, z + sz * (d / 2 - .4) + .15) for sx in (-1, 1) for sz in (-1, 1)]; boxes += [[x + sx * (w / 2 - .4), f + h / 2, z + sz * (d / 2 - .4), .3, h, .3] for sx in (-1, 1) for sz in (-1, 1)]; return
    M.mat('render', '#8A8C8E'); pitched = p['id'][0] in 'NSJ' or p['id'] in ('E1', 'I4', 'F1') and b['name'] != 'clock tower'
    if b['name'] == 'tower': M.cyl(3.4, f + 17, f + 25, 20, x, z); [M.box(x + sx * 2.6 - .15, f, z + sz * 2.6 - .15, x + sx * 2.6 + .15, f + 17, z + sz * 2.6 + .15) for sx in (-1, 1) for sz in (-1, 1)]; boxes.append([x, f + 1.5, z, 6, 3, 6]); return
    e = h * (.58 if p['id'][0] == 'N' and h < 5 else .68) if pitched else h; M.box(x - w / 2, f - .6, z - d / 2, x + w / 2, f + e, z + d / 2, .02)
    if pitched:
        M.mat('shingle', '#55585A'); o = .3
        for s in (-1, 1): a = [(x - w / 2 - o, f + e - .1, z + s * (d / 2 + o)), (x + w / 2 + o, f + e - .1, z + s * (d / 2 + o)), (x + w / 2 + o, f + h, z), (x - w / 2 - o, f + h, z)]; M.quad(*(a if s > 0 else [a[1], a[0], a[3], a[2]]))
        M.mat('render', '#8A8C8E')
        for s in (-1, 1): a = [(x + s * w / 2, f + e, z + d / 2), (x + s * w / 2, f + e, z - d / 2), (x + s * w / 2, f + h, z)]; M.poly(a if s > 0 else a[::-1])
    boxes.append([x, f + e / 2, z, w, e, d]); occ.append([x, f + e / 2, z, w - .6, e - .3, d - .6])
def build(out, done=()):
    for p in P['plots']:
        for i, b in enumerate(p['buildings']):
            if p['id'] == 'A1' or p['id'] in done or (p['id'], b['name']) in done: continue
            M = Mesh(); bx, oc = [], []; mass(p, b, M, bx, oc); out.append((f"mass_{p['id'].lower()}_{i}", M, 'town_solid', dict(boxes=bx, occ=oc)))
