"""Hex Sign: the lettering of Rust to Riches. Drawn for this game from straight strokes and one angle: the 60 degrees of a bolt head.

Every glyph is a list of closed contours in font units (baseline 0, capitals 700 high). Outer contours run clockwise, holes counterclockwise.
Used by make_logo.py for the logo and by make_font.py for hex_sign.ttf, so garage signs in the world match the logo.
"""
H, S, T = 700, 142, 124        # cap height, upright stroke, level stroke
CX, CY = 44, 76                # the outer cut corner: 60 degrees
IX, IY = 18, 31                # the inner cut corner
R3 = 3 ** 0.5
W = 410                        # width of a normal letter


def cut(x0, y0, x1, y1, cx=CX, cy=CY, tl=1, tr=1, br=1, bl=1):
    """A clockwise rectangle with corners cut where the flag is 1."""
    p = []
    p += [(x0, y1 - cy), (x0 + cx, y1)] if tl else [(x0, y1)]
    p += [(x1 - cx, y1), (x1, y1 - cy)] if tr else [(x1, y1)]
    p += [(x1, y0 + cy), (x1 - cx, y0)] if br else [(x1, y0)]
    p += [(x0 + cx, y0), (x0, y0 + cy)] if bl else [(x0, y0)]
    return p


def hole(*a, **k):
    return cut(*a, **{"cx": IX, "cy": IY, **k})[::-1]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]


def hexagon(cx, cy, r, turn=0.0):
    """Flats at the top and bottom, r from the middle to a corner. Clockwise."""
    from math import cos, sin, radians
    return [(cx + r * cos(radians(-60 * i + turn)), cy + r * sin(radians(-60 * i + turn))) for i in range(6)]


def glyphs():
    g = {}
    E = 70 * T / 124           # how far a stroke's end leans back
    M = H / 2 + 8              # the waist sits a little above the middle
    lo, hi = M - T / 2, M + T / 2

    def add(ch, w, *c):
        g[ch] = (w, list(c))

    # A stands like an arch: the top corners are cut, the feet are square.
    add("A", W, [(0, 0), (0, H - CY * 1.7), (CX * 1.7, H), (W - CX * 1.7, H), (W, H - CY * 1.7), (W, 0), (W - S, 0), (W - S, 170), (S, 170), (S, 0)],
        [(S, 170 + T * .92), (W - S, 170 + T * .92), (W - S, H - T - 50), (W - S - 29, H - T), (S + 29, H - T), (S, H - T - 50)][::1])
    add("B", W, [(0, 0), (0, H), (W - 14 - CX, H), (W - 14, H - CY), (W - 14, M + 46), (W - 40, M), (W, M - 58), (W, CY), (W - CX, 0)],
        hole(S, hi - 8, W - 14 - S, H - T, tl=0, bl=0), hole(S, T, W - S, lo - 8 + 6, tl=0, bl=0))
    c_top, c_bot = H - 232, 232
    add("C", W, [(0, CY), (0, H - CY), (CX, H), (W - CX, H), (W, H - CY), (W, c_top), (W - S, c_top), (W - S, H - T - IY), (W - S - IX, H - T), (S + IX, H - T), (S, H - T - IY),
                 (S, T + IY), (S + IX, T), (W - S - IX, T), (W - S, T + IY), (W - S, c_bot), (W, c_bot), (W, CY), (W - CX, 0), (CX, 0)])
    add("D", W, cut(0, 0, W, H, tl=0, bl=0), hole(S, T, W - S, H - T, tl=0, bl=0))
    w = 356
    add("E", w, [(0, 0), (0, H), (w, H), (w - E, H - T), (S, H - T), (S, hi), (w - 38, hi), (w - 38, lo), (S, lo), (S, T), (w - E, T), (w, 0)])
    add("F", w - 6, [(0, 0), (0, H), (w - 6, H), (w - 6 - E, H - T), (S, H - T), (S, hi - 10), (w - 44, hi - 10), (w - 44, lo - 10), (S, lo - 10), (S, 0)])
    add("G", W, [(0, CY), (0, H - CY), (CX, H), (W - CX, H), (W, H - CY), (W, c_top), (W - S, c_top), (W - S, H - T - IY), (W - S - IX, H - T), (S + IX, H - T), (S, H - T - IY),
                 (S, T + IY), (S + IX, T), (W - S - IX, T), (W - S, T + IY), (W - S, 262), (W - S - 70, 262), (W - S - 70, 262 + T * .9), (W, 262 + T * .9), (W, CY), (W - CX, 0), (CX, 0)])
    add("H", W + 6, [(0, 0), (0, H), (S, H), (S, hi), (W + 6 - S, hi), (W + 6 - S, H), (W + 6, H), (W + 6, 0), (W + 6 - S, 0), (W + 6 - S, lo), (S, lo), (S, 0)])
    add("I", S, rect(0, 0, S, H))
    w = 350
    add("J", w, [(0, CY), (0, 218), (S, 218), (S, T + IY), (S + IX, T), (w - S - IX, T), (w - S, T + IY), (w - S, H), (w, H), (w, CY), (w - CX, 0), (CX, 0)])
    w = 428
    add("K", w, [(0, 0), (0, H), (S, H), (S, 438), (w - S - 34, H), (w - 6, H), (238, M), (w, 0), (w - S - 26, 0), (S, 258), (S, 0)])
    w = 336
    add("L", w, [(0, 0), (0, H), (S, H), (S, T), (w - E, T), (w, 0)])
    w = 560
    m = w / 2
    add("M", w, [(0, 0), (0, H), (150, H), (m, 392), (w - 150, H), (w, H), (w, 0), (w - 136, 0), (w - 136, 420), (m + 40, 196), (m - 40, 196), (136, 420), (136, 0)])
    w = 432
    add("N", w, [(0, 0), (0, H), (138, H), (w - 136, 300), (w - 136, H), (w, H), (w, 0), (w - 138, 0), (136, 400), (136, 0)])
    add("O", W, cut(0, 0, W, H), hole(S, T, W - S, H - T))
    pb = 262
    add("P", W, [(0, 0), (0, H), (W - CX, H), (W, H - CY), (W, pb + CY), (W - CX, pb), (S, pb), (S, 0)], hole(S, pb + T, W - S, H - T, tl=0, bl=0))
    add("Q", W, [(0, CY), (0, H - CY), (CX, H), (W - CX, H), (W, H - CY), (W, CY + 34), (W - 26, 62), (W + 14, -56), (W - 134, -56), (W - 156, 0), (CX, 0)], hole(S, T, W - S, H - T))
    rb = 270
    add("R", W + 4, [(0, 0), (0, H), (W - CX, H), (W, H - CY), (W, rb + CY), (W - 54, rb + 6), (W + 4, 0), (W + 4 - S - 8, 0), (W - S - 66, rb), (S, rb), (S, 0)],
        hole(S, rb + T, W - S, H - T, tl=0, bl=0))
    st, sb = M + T / 2 + 74, M - T / 2 - 74
    add("S", W, [(CX, H), (W - CX, H), (W, H - CY), (W, st), (W - S, st), (W - S, H - T - IY), (W - S - IX, H - T), (S + IX, H - T), (S, H - T - IY), (S, hi + IY), (S + IX, hi),
                 (W - CX, hi), (W, hi - CY), (W, CY), (W - CX, 0), (CX, 0), (0, CY), (0, sb), (S, sb), (S, T + IY), (S + IX, T), (W - S - IX, T), (W - S, T + IY), (W - S, lo - IY),
                 (W - S - IX, lo), (CX, lo), (0, lo + CY), (0, H - CY)])
    w = 392
    a = (w - S) / 2
    add("T", w, [(0, H), (w, H), (w - E, H - T), (a + S, H - T), (a + S, 0), (a, 0), (a, H - T), (E, H - T)])
    add("U", W + 2, [(0, CY), (0, H), (S, H), (S, T + IY), (S + IX, T), (W + 2 - S - IX, T), (W + 2 - S, T + IY), (W + 2 - S, H), (W + 2, H), (W + 2, CY), (W + 2 - CX, 0), (CX, 0)])
    w = 430
    m = w / 2
    add("V", w, [(0, H), (S + 6, H), (m, 232), (w - S - 6, H), (w, H), (m + 74, 0), (m - 74, 0)])
    w = 610
    m = w / 2
    add("W", w, [(0, H), (S - 2, H), (180, 268), (m - 62, H - 90), (m + 62, H - 90), (w - 180, 268), (w - S + 2, H), (w, H), (w - 104, 0), (w - 232, 0), (m, 372), (232, 0), (104, 0)])
    w = 436
    m = w / 2
    add("X", w, [(4, H), (164, H), (m, 480), (w - 164, H), (w - 4, H), (m + 84, 356), (w, 0), (w - 162, 0), (m, 228), (162, 0), (0, 0), (m - 84, 356)])
    w = 424
    m = w / 2
    add("Y", w, [(0, H), (156, H), (m, 420), (w - 156, H), (w, H), (m + S / 2, 270), (m + S / 2, 0), (m - S / 2, 0), (m - S / 2, 270)])
    w = 380
    add("Z", w, [(12, H), (w - 6, H), (w - 6, H - T - 6), (176, T), (w, T), (w, 0), (0, 0), (0, T + 6), (204, H - T), (12, H - T)])
    # figures, all one width so prices line up
    F = 396
    o = 14                     # the zero is a shade narrower than the letter O
    add("0", F, cut(o / 2, 0, F - o / 2, H), hole(o / 2 + S, T, F - o / 2 - S, H - T))
    add("1", F, [(70, 548), (70, 662), (150, H), (276, H), (276, T), (356, T), (356, 0), (54, 0), (54, T), (134, T), (134, 566)])
    add("2", F, [(6, 470), (6, H - CY), (6 + CX, H), (F - 10 - CX, H), (F - 10, H - CY), (F - 10, 396), (F - 32, 356), (188, T), (F - 6, T), (F - 6, 0), (6, 0), (6, 132),
                 (F - 10 - S - 4, 412), (F - 10 - S, 424), (F - 10 - S, H - T - IY), (F - 10 - S - IX, H - T), (6 + S + IX, H - T), (6 + S, H - T - IY), (6 + S, 470)])
    add("3", F, [(6, 486), (6, H - CY), (6 + CX, H), (F - 14 - CX, H), (F - 14, H - CY), (F - 14, M + 50), (F - 42, M), (F - 6, M - 60), (F - 6, CY), (F - 6 - CX, 0), (6 + CX, 0), (6, CY), (6, 214),
                 (6 + S, 214), (6 + S, T + IY), (6 + S + IX, T), (F - 6 - S - IX, T), (F - 6 - S, T + IY), (F - 6 - S, lo - IY), (F - 6 - S - IX, lo), (132, lo), (132, hi), (F - 14 - S - IX, hi), (F - 14 - S, hi + IY),
                 (F - 14 - S, H - T - IY), (F - 14 - S - IX, H - T), (6 + S + IX, H - T), (6 + S, H - T - IY), (6 + S, 486)])
    add("4", F, [(178, H), (330, H), (330, 262), (F, 262), (F, 262 - T + 6), (330, 262 - T + 6), (330, 0), (330 - S + 6, 0), (330 - S + 6, 262 - T + 6), (0, 262 - T + 6), (0, 262)],
        [(136, 262), (194, 262), (194, 440)][::1])
    add("5", F, [(20, H), (F - 20, H), (F - 20, H - T), (20 + S - 6, H - T), (20 + S - 6, hi + 26), (F - 6 - CX, hi + 26), (F - 6, hi + 26 - CY), (F - 6, CY), (F - 6 - CX, 0), (8 + CX, 0), (8, CY), (8, 206),
                 (8 + S, 206), (8 + S, T + IY), (8 + S + IX, T), (F - 6 - S - IX, T), (F - 6 - S, T + IY), (F - 6 - S, lo + 26 - IY), (F - 6 - S - IX, lo + 26), (20, lo + 26)])
    add("6", F, [(6, CY), (6, H - CY), (6 + CX, H), (F - 10 - CX, H), (F - 10, H - CY), (F - 10, 496), (F - 10 - S, 496), (F - 10 - S, H - T - IY), (F - 10 - S - IX, H - T), (6 + S + IX, H - T), (6 + S, H - T - IY),
                 (6 + S, hi + 18), (F - 6 - CX, hi + 18), (F - 6, hi + 18 - CY), (F - 6, CY), (F - 6 - CX, 0), (6 + CX, 0)], hole(6 + S, T, F - 6 - S, lo + 18))
    add("7", F, [(14, H), (F - 8, H), (F - 8, H - T - 4), (212, 0), (54, 0), (222, H - T), (14, H - T)])
    add("8", F, [(6, CY), (6, M - 60), (40, M), (16, M + 50), (16, H - CY), (16 + CX, H), (F - 16 - CX, H), (F - 16, H - CY), (F - 16, M + 50), (F - 40, M), (F - 6, M - 60), (F - 6, CY), (F - 6 - CX, 0), (6 + CX, 0)],
        hole(16 + S - 6, hi - 6, F - 16 - S + 6, H - T), hole(6 + S, T, F - 6 - S, lo - 6))
    add("9", F, [(F - x, H - y) for x, y in g["6"][1][0]], [(F - x, H - y) for x, y in g["6"][1][1]])
    # punctuation
    P = 136
    add(".", P, rect(0, 0, P, 126))
    add(",", P, [(0, 126), (P, 126), (P, 20), (70, -96), (-10, -96), (22, 0), (0, 0)])
    add(":", P, rect(0, 90, P, 216), rect(0, 390, P, 516))
    add("'", 116, [(0, H), (116, H), (92, 470), (24, 470)])
    add("-", 220, rect(0, 288, 220, 288 + 112))
    add("/", 300, [(196, H), (300, H), (104, 0), (0, 0)])
    add("!", S, [(0, H), (S, H), (S - 16, 206), (16, 206)], rect(3, 0, S - 3, 128))
    add("&", 478, [(478, 0), (308, 0), (276, 44), (232, 0), (CX, 0), (0, CY), (0, 300), (62, 372), (24, 440), (24, H - CY), (24 + CX, H), (300 - CX + 20, H), (320, H - CY), (320, 452), (262, 372), (330, 268), (372, 330), (478, 330), (478, 316), (396, 158)],
        [(142, 296), (232, 158), (196, 116), (160, 116), (142, 147)], [(172, 474), (162, 494), (162, 562), (178, 588), (192, 588), (192, 502)])
    add("$", W, *[c for c in [g["S"][1][0]]], rect(W / 2 - 48, H - 2, W / 2 + 48, H + 78), rect(W / 2 - 48, -78, W / 2 + 48, 2))
    add("?", F, [(6, 480), (6, H - CY), (6 + CX, H), (F - 10 - CX, H), (F - 10, H - CY), (F - 10, 420), (F - 40, 366), (268, 300), (268, 206), (130, 206), (130, 340), (F - 10 - S - 4, 440), (F - 10 - S, 452),
                 (F - 10 - S, H - T - IY), (F - 10 - S - IX, H - T), (6 + S + IX, H - T), (6 + S, H - T - IY), (6 + S, 480)], rect(130, 0, 268, 126))
    return g


SPACE, GAP = 190, 50           # word space, and the gap between two uprights
# how much closer a pair may stand, because of the shapes that face each other
TIGHT = {"LT": 70, "LY": 70, "LV": 60, "TA": 40, "AT": 30, "TO": 14, "FA": 40, "PA": 50, "AV": 44, "VA": 44, "AY": 44, "YA": 44, "TJ": 40, "RT": 10, "RY": 14, "KO": 14, "ST": 6, "TS": 6, "L'": 60, "Y.": 60, "V.": 60, "T.": 60,
         "TC": 14, "KA": 10, "RV": 10, "OT": 14, "DT": 10, "EY": 14, "VE": 10, "YE": 20, "YO": 24, "YS": 20, "CT": 10, "UT": 6}


def bearing(ch, side):
    """Half the gap at one side of a letter: less where the side is open or slanted."""
    slim = {"T": 14, "V": 8, "W": 8, "Y": 8, "X": 12, "A": 20, "K": (GAP / 2, 10), "L": (GAP / 2, 12), "F": (GAP / 2, 14), "E": (GAP / 2, 18), "Z": 16, "J": (14, GAP / 2), "O": 21, "C": (21, 20), "S": 20, "D": (GAP / 2, 21), "R": (GAP / 2, 16),
            "P": (GAP / 2, 19), "Q": 21, "G": 21, "B": (GAP / 2, 20)}.get(ch, GAP / 2)
    return slim if isinstance(slim, (int, float)) else slim[side]


def line(text, g=None):
    """Set a line of capitals. Returns (contours, width)."""
    g = g or glyphs()
    out, x, last = [], 0.0, ""
    for ch in text:
        if ch == " ":
            x += SPACE
            last = ""
            continue
        w, cs = g[ch]
        x += bearing(ch, 0) if last else 0
        x -= TIGHT.get(last + ch, 0)
        out += [[(px + x, py) for px, py in c] for c in cs]
        x += w + bearing(ch, 1)
        last = ch
    return out, x - (bearing(last, 1) if last else 0)


def area(c):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1])) / 2


def draw(im, contours, fill, at=(0, 0), k=1.0, back=None):
    """Draw contours with PIL, y up from `at`. Even-odd is enough: nothing overlaps."""
    from PIL import Image, ImageDraw, ImageChops
    mask = Image.new("1", im.size, 0)
    for c in contours:
        m = Image.new("1", im.size, 0)
        ImageDraw.Draw(m).polygon([(at[0] + x * k, at[1] - y * k) for x, y in c], fill=1)
        mask = ImageChops.logical_xor(mask, m)
    im.paste(Image.new(im.mode, im.size, fill), (0, 0), mask)
