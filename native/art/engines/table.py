"""The bolt table of an engine: what the layouts of the six and the two share. The four and the V8 bring their own.

F, Fst, bolts = table() gives an empty list, the class that fills it, and a short way to write rows of equal bolts.
"""
import numpy as np

PITCH = {5: .8, 6: 1.0, 8: 1.25, 9: 1.0, 10: 1.5, 12: 1.75, 14: 1.5, 18: 1.5}


def table():
    F = []

    class Fst:
        """seat: point under the head. d: out of the hole. L: thread below the seat. into: tapped part. thru: parts it passes. own: the part itself is the fastener."""

        def __init__(s, part, i, kind, M, hexa, L, seat, d, torque, into, thru=None, pitch=None, head='hex', typ=None, own=False):
            s.part, s.id, s.kind, s.M, s.hex, s.L = part, (f'{part}_{i}' if i else part), kind, M, hexa, L
            s.seat, s.d = np.asarray(seat, float), np.asarray(d, float)
            s.torque, s.into, s.thru, s.head = torque, into, thru if thru is not None else [part], head
            s.pitch, s.type, s.own = pitch or PITCH.get(M, 1.0), typ or kind, own
            F.append(s)

        @property
        def tip(s):
            return s.seat - s.d * s.L

        @property
        def mesh(s):
            return f'{s.kind}_m{s.M}_h{s.hex}_l{int(round(s.L))}'

    def bolts(part, pts, *a, **k):
        for i, p in enumerate(pts):
            Fst(part, i + 1, 'bolt', *a[:3], p, *a[3:], **k)
    return F, Fst, bolts
