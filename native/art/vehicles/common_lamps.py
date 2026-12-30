"""Lamp units for cars with a flat lamp band across the nose and wide lamps in the tail. A car's trim file calls these with its own places."""
from common_trim import *
from car import *
from kit import *
def bowl(c, hx, hz, d=.056, lean=.040, n=32, lens=None):
    """Square-shouldered reflector with its bulb. c: middle at the bottom of the bowl; hx, hz half size at the rim; lens(x, z) -> y of the glass."""
    t = np.arange(n) / n * 2 * np.pi; G = []; m = MB(); sg = lambda v, e: np.sign(v) * np.abs(v) ** e
    for q in np.linspace(0, 1, 9): k = lerp(6., 2., 1 - q); r = .016 / max(hx, hz) + (1 - .016 / max(hx, hz)) * q ** .55; e = 2 / k; x = sg(np.cos(t), e) * r * hx; z = sg(np.sin(t), e) * r * hz; G.append(np.stack([c[0] + x, np.full(n, c[1] + d * q) - lean * np.maximum(x, 0) ** 2 / hx ** 2 * q, c[2] + z], 1))
    G = np.stack(G, 1); grid(m, G, cu=True, mat='reflector'); f = m.p[0]; x = f['P'][f['F'][0]]
    if np.cross(x[1] - x[0], x[2] - x[0])[1] < 0: m.flip()
    e = 2 / 14; ox, oz = c[0] + sg(np.cos(t), e) * (hx + .0055), c[2] + sg(np.sin(t), e) * (hz + .003); b = MB(); grid(b, np.stack([G[:, -1], np.stack([ox, lens(ox, oz) - .007, oz], 1)]), cv=True, mat='reflector'); fixf(b.p[0], V(0, 1, 0)); m.join(b)
    B = xf(A(c) + V(0, .004, 0), V(0, 1, 0)); lathe(m, [(.016, 0), (.016, .004), (.006, .006)], 14, B, 'steel_zinc'); bulb(m, B, .006, .034); lathe(m, [(.0075, .030), (.0075, .041), (0, .043)], 10, B, 'steel_zinc'); return m
def front(YL, xi, xm, zb, zt, yb=(2.000, 1.975), xo=.735, bowls=2):
    """Right side: head lamp from xi to xm behind one glass, indicator from there round the corner to YL on the side. yb: back wall at xi and at xo. name -> MB"""
    o = {}; wi, wm = float(w_face(xi, (zb + zt) / 2)[0, 0]), float(w_face(xm, (zb + zt) / 2)[0, 0]); box = lambda a, b, r: rpoly([(a, zb, r), (b, zb, r), (b, zt, r), (a, zt, r)], .03)
    m = MB(); lens(m, SIDE, box(wm + .004, wi, .008), np.linspace(wm + .012, wi - .008, 46), np.linspace(zb + .012, zt - .012, 5), 'lens_clear', -.003, amp=.20, pitch=(wi - wm) / 22, ax=V(1, .25, 0)); o['glass_head_r'] = m
    m = MB(); lens(m, SIDE, box(YL + .003, wm - .001, .006), np.linspace(YL + .012, wm - .009, 14), np.linspace(zb + .008, zt - .008, 25), 'lens_amber', -.003, amp=.28, pitch=.0105, ax=V(0, 0, 1), along=1); o['light_indicator_fr'] = m
    ly = lambda x, z: FACE(np.stack([np.broadcast_to(x, np.shape(z)), z], 1))[0][:, 1]; m = MB(); w = (xm - xi - .012) / bowls; zc = (zb + zt) / 2
    for i in range(bowls): x = xi + .006 + w * (i + .5); m.join(bowl(V(x, float(ly(np.array([x]), np.array([zc]))[0]) - .076, zc), w / 2 - .007, (zt - zb) / 2 - .006, lean=.012 + .02 * i, lens=ly))
    o['light_head_r'] = m; m = MB(); L = rpoly([(YL + .001, zb - .001, .006), (wi + .003, zb - .001, .006), (wi + .003, zt + .001, .006), (YL + .001, zt + .001, .006)], .022); P0, _ = SIDE(L, -.004); back = lambda x: np.interp(x, [xi, xm, xo], [yb[0], yb[0] - .004, yb[1]])
    P1 = P0 * 1; P1[:, 0] = np.minimum(P0[:, 0], xo); P1[:, 1] = np.minimum(P0[:, 1] - .012, back(P1[:, 0])); f = MB(); grid(f, np.stack([P0, P1]), cv=True, mat=PB); m.join(f); m.join(copy(f).flip())
    x = np.array([xi - .003, lerp(xi, xm, .5), xm, xo + .012]); grid(m, np.stack([np.stack([x, back(x) + .001, 0 * x + z], 1) for z in (zb, zt)], 1), mat=PB); fixf(m.p[-1], V(0, 1, 0))
    d = np.array([[wm + .0015, z] for z in np.linspace(zb, zt, 5)]); D0, _ = SIDE(d, -.001); D1 = D0 * 1; D1[:, 1] = back(xm)
    for s in (-1, 1): grid(m, np.stack([D0 + V(s * .0022, 0, 0), D1 + V(s * .0022, 0, 0)]), mat=PB); fixf(m.p[-1], V(s, 0, 0))
    grid(m, np.stack([D0 + V(-.0022, 0, 0), D0 + V(.0022, 0, 0)]), mat=PB); fixf(m.p[-1], V(0, 1, 0)); P, N = SIDE(np.array([[lerp(YL, wm, .55), zc]])); bulb(m, xf(P[0] - N[0] * .036, N[0]), .009, .02); o['lamp_front_r'] = m; return o
def rear(loop, cells, depth=.036):
    """Right side. loop(g): outline of the opening in the side chart, g inside it. cells: (name, material, x outside or None for the edge on the side, x inside or None, z low, z high). name -> MB"""
    o = {}; L0 = loop(0); wo = L0[:, 0].max(); z0, z1 = L0[:, 1].min(), L0[:, 1].max(); xi = min(abs(SIDE.raw(L0)[:, 0])); g = .0008; W_ = lambda x, z: wo if x is None else float(w_tail(x, z)[0, 0])
    for nm, mat, xa, xb, a, b in cells:
        a_, b_ = max(a, z0) + g, min(b, z1) - g; ra = lambda x, z: .011 if x is None and (abs(z - z0) < .003 or abs(z - z1) < .003) else .001; ea, eb = (0 if xa is None else g), (0 if xb is None else g); in_ = lambda z: float(np.interp(z, [z0, z1], [W_(xi, z0), W_(xi, z1)])) if xb is None else W_(xb, z) + eb
        L = rpoly([(W_(xa, a_) - ea, a_, ra(xa, a_)), (W_(xa, b_) - ea, b_, ra(xa, b_)), (in_(b_), b_, ra(xb, b_)), (in_(a_), a_, ra(xb, a_))], .018); m = MB(); u0, u1 = L[:, 0].max(), L[:, 0].min(); lens(m, SIDE, L, np.linspace(u0 - .008, u1 + .008, max(4, int((u0 - u1) / .022))), np.linspace(a_ + .004, b_ - .004, int((b_ - a_) / .0030)), mat, .0015, amp=.30, pitch=.0085, ax=V(0, 0, 1), along=1, thick=.007); o[nm] = o[nm].join(m) if nm in o else m
    m = MB(); L = loop(.0005); P0, N0 = SIDE(L, -.002); P1 = P0 - N0 * depth; f = MB(); grid(f, np.stack([P0, P1]), cv=True, mat=PB); m.join(f); m.join(copy(f).flip()); w = np.linspace(wo - .001, L0[:, 0].min() + .001, 16); q = MB(); grid(q, np.stack([SIDE(np.stack([np.minimum(np.maximum(w, W_(xi, z)), wo), 0 * w + z], 1), -.002 - depth)[0] for z in np.linspace(z0, z1, 4)], 1), mat='reflector'); fixf(q.p[0], V(.3, -1, 0)); m.join(q)
    done = set()
    for nm, mat, xa, xb, a, b in cells:                                # walls between the chambers, a bulb in each
        for z in (a, b):
            if z0 + .003 < z < z1 - .003 and (z, xa) not in done:
                done.add((z, xa)); w = np.linspace(W_(xa, z), W_(xi if xb is None else xb, z), 10); q = [SIDE(np.stack([w, 0 * w + z], 1), d)[0] for d in (-.0035, -.002 - depth)]
                for s in (-1, 1): k = MB(); grid(k, np.stack([q[0] + V(0, 0, s * .001), q[1] + V(0, 0, s * .001)]), mat='reflector'); fixf(k.p[0], V(0, 0, s)); m.join(k)
        if xa is not None:
            z = np.linspace(max(a, z0), min(b, z1), 4); w = np.array([W_(xa, k) for k in z]); q = [SIDE(np.stack([w, z], 1), d)[0] for d in (-.0035, -.002 - depth)]
            for s in (-1, 1): k = MB(); grid(k, np.stack([q[0] + V(s * .001, 0, 0), q[1] + V(s * .001, 0, 0)]), mat='reflector'); fixf(k.p[0], V(s, 0, 0)); m.join(k)
        zc = (max(a, z0) + min(b, z1)) / 2; wc = (W_(xa, zc) + W_(xi if xb is None else xb, zc)) / 2; Pc, Nc = SIDE(np.array([[wc, zc]]), -.001 - depth); bulb(m, xf(Pc[0], Nc[0]), .008, .017)
    o['lamp_rear_r'] = m; return o
def strip(ch, path, w=.004, h=.0035, off=0, mat='chrome'):
    """Narrow bright strip on a surface."""
    m = MB(); on_chart(m, ch, path, rpoly([(-w, -.001), (-w, h * .5), (-w * .6, h, .001), (w * .6, h, .001), (w, h * .5), (w, -.001)], .1, arc=2), off, mat=mat); return m
