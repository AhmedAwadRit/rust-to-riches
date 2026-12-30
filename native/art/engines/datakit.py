"""What the data writers of all engines share: a part's entry, its fasteners from the layout table, and the file itself.

Directions are given in the workshop's axes (Blender, millimeters, +X belt end, +Z up); the file has Godot's, after the engine has been turned the way it sits in the car.
"""
import json, os
import numpy as np

UP, DOWN, BELT, GEAR = (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)


def turn(deg):
    """Rows of a turn about the vertical axis: v' = v @ turn(deg)."""
    a = np.radians(deg)
    return np.round(np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]), 9)


def to_game(d, L):
    x, y, z = np.asarray(d, float) @ turn(getattr(L, 'TURN', 0))
    return [round(float(q), 4) + 0.0 for q in (x, z, -y)]


def from_game(s, L):
    return np.array([s[0], -s[2], s[1]], float) @ turn(getattr(L, 'TURN', 0)).T


class Book:
    def __init__(self, L, names):
        self.L, self.names, self.parts = L, names, []

    def part(self, i, name, about, sys_, kg, price, slide, travel, by=(), holds=(), on=None, shows=(), cures=(), where='bay', wear=False, **more):
        d = dict(id=i, name=name, about=about, sys=sys_, kg=kg, price=price, consumable=wear, slide=to_game(slide, self.L), travel=round(travel / 1000, 4),
                 blocked_by=list(by), holds=list(holds), fasteners=[self.fastener(f) for f in self.L.F if f.part == i], shows=list(shows), cures=list(cures), where=where)
        if on:
            d['rides_on'] = on
        d.update(more)
        self.parts.append(d)

    def fastener(self, f):
        head = 'hand' if f.head == 'hand' else f.head
        typ = {'cap': 'plug', 'wingnut': 'nut'}.get(f.type, f.type)
        size = f.hex if head == 'hex' else {'clamp': 7, 'clip': 0}.get(f.kind, 76 if f.type == 'filter' else f.M)
        d = dict(id=f.id, type=typ, head=head, size=size, thread=max(int(round(f.L)), 8), pitch=f.pitch, torque=f.torque or 1)
        if f.id in self.names:
            d['name'] = self.names[f.id]
        return d

    def write(self, out, order=(), ring=(), **top):
        """order: parts whose bolts are listed in tightening order already. ring: parts with six bolts in a circle, done crosswise."""
        P = self.parts
        d = dict(**top, parts=P)
        for p in P:
            n = len(p['fasteners'])
            if p['id'] in order:
                p['order'] = [f['id'] for f in p['fasteners']]
            elif p['id'] in ring:
                p['order'] = [p['fasteners'][k]['id'] for k in (0, 3, 1, 4, 2, 5)]
        ids = {p['id'] for p in P}
        for p in P:
            for k in ('blocked_by', 'holds'):
                assert set(p[k]) <= ids, (p['id'], k, set(p[k]) - ids)
            for h in p['holds']:
                q = next(q for q in P if q['id'] == h)
                if p['id'] not in q['blocked_by']:
                    q['blocked_by'].append(p['id'])
        left = {f.id for f in self.L.F} - {f['id'] for p in P for f in p['fasteners']}
        assert not left, left
        os.makedirs(os.path.dirname(out), exist_ok=True)
        s = json.dumps(d, ensure_ascii=False)
        # one part per line block: readable, and small changes give small diffs
        lines = ['{'] + [f' {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)},' for k, v in d.items() if k != 'parts'] + [' "parts": [']
        for i, p in enumerate(P):
            f = p['fasteners']
            a = {k: v for k, v in p.items() if k != 'fasteners'}
            t = '  ' + json.dumps(a, ensure_ascii=False)[:-1] + ',\n   "fasteners": ['
            t += ('\n' + ',\n'.join('    ' + json.dumps(x, ensure_ascii=False) for x in f) + '\n   ]}') if f else ']}'
            lines.append(t + (',' if i < len(P) - 1 else ''))
        lines += [' ]', '}']
        open(out, 'w', encoding='utf8', newline='\n').write('\n'.join(lines) + '\n')
        assert json.loads(open(out, encoding='utf8').read()) == json.loads(s)
        print(len(P), 'parts,', sum(len(p['fasteners']) for p in P), 'fasteners')


def names(p, n):
    return [f'{p}_{i + 1}' for i in range(n)]
