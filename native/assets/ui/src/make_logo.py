"""Builds the Rust to Riches logo, its sign version and the app icon from letters.py.   python make_logo.py

The idea: one R, two lines high, starts both words, so the name reads RUST TO / RICHES. Its bowl is a hex nut and there is a bolt in it.
"""
import os
from PIL import Image
from letters import H, R3, area, cut, draw, glyphs, hexagon, line, rect

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CARBON, IVORY, ORANGE, SILVER = "#101214", "#F1EFE9", "#E87832", "#A2ABB5"
LEAD = 98                      # between the two lines
HT = 2 * H + LEAD              # height of the big R


def big_r(nut=940, stem=240, hole=252, leg=304):
    """(contours, middle of the bolt, right edge)"""
    r = nut / R3
    cx = stem + hole - 34
    b = HT - nut
    dx = b / R3
    out = [(0, 0), (0, HT), (cx + r / 2, HT), (cx + r, HT - nut / 2), (cx + r / 2, b), (cx + r / 2 + dx, 0), (cx + r / 2 + dx - leg, 0), (cx + r / 2 - leg, b), (stem, b), (stem, 0)]
    mid = (cx, HT - nut / 2)
    return [out, hexagon(*mid, hole)[::-1]], mid, max(cx + r, cx + r / 2 + dx)


def stretch(cs, w, by):
    """Widen a letter without fattening its strokes: everything right of its middle moves over."""
    return [[(x + (by if x > w / 2 else 0), y) for x, y in c] for c in cs], w + by


def words():
    """UST TO over ICHES, both the same width."""
    g = glyphs()
    top, wt = line("UST", g)
    to, w2 = line("TO", g)
    x = wt + 124
    top += [[(a + x, b) for a, b in c] for c in to]
    wide = x + w2
    names, gap = "ICHES", 62
    plain = sum(g[c][0] for c in names) + gap * 4 - 18
    more = (wide - plain) / 4
    low, x = [], 0
    for i, ch in enumerate(names):
        w, cs = g[ch]
        if ch != "I":
            cs, w = stretch(cs, w, more)
        low += [[(a + x, b) for a, b in c] for c in cs]
        x += w + gap - (18 if ch == "E" else 0)
    return [[(a, b + H + LEAD) for a, b in c] for c in top] + low, wide


R, MID, R_EDGE = big_r()
X0 = R_EDGE + 66
WORDS, WW = words()
WORDS = [[(x + X0, y) for x, y in c] for c in WORDS]
WIDTH = X0 + WW
BOLT = hexagon(*MID, 200)
BOLT_FULL = hexagon(*MID, 256)


def path(contours, dx=0.0, dy=0.0, k=1.0):
    return " ".join("M" + " L".join(f"{dx + x * k:.1f} {dy - y * k:.1f}" for x, y in c) + " Z" for c in contours)


def svg(name, w, h, parts, note=""):
    body = "\n".join(f'  <path fill="{f}" fill-rule="evenodd" d="{path(c, *a)}"/>' for c, f, a in parts)
    with open(os.path.join(OUT, name), "w", newline="\n") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}">\n{body}\n</svg>\n')


K = 0.25
W_, H_ = WIDTH * K, HT * K
A = (0, H_, K)
svg("logo.svg", W_, H_, [(R + WORDS, IVORY, A), ([BOLT], ORANGE, A)])
svg("logo_on_light.svg", W_, H_, [(R + WORDS, CARBON, A), ([BOLT], ORANGE, A)])
svg("logo_one_color.svg", W_, H_, [(R + WORDS + [BOLT], "#FFFFFF", A)])
svg("mark.svg", R_EDGE * K, H_, [(R, IVORY, A), ([BOLT], ORANGE, A)])
# the pieces the opening animation moves
svg("logo_r.svg", W_, H_, [(R, "#FFFFFF", A)])
svg("logo_words.svg", W_, H_, [(WORDS, "#FFFFFF", A)])
b = 200
svg("logo_bolt.svg", 2 * b * K, 2 * b * K, [([hexagon(0, 0, b)], "#FFFFFF", (b * K, b * K, K))])

# The painted sign: an ivory board, a frame line, the name, and what they do here.
SW, SH = 1600, 400
sk = 0.158
lx, base = 64, SH / 2 + HT * sk / 2
sx = lx + WIDTH * sk + 66
rule = [rect(sx, 0, sx + 5, HT * sk)]
g = glyphs()
parts = [([cut(0, 0, SW, SH, 26, 45)], CARBON, (0, SH, 1)), ([cut(9, 9, SW - 9, SH - 9, 22, 38)], IVORY, (0, SH, 1)),
         (R + WORDS, CARBON, (lx, base, sk)), ([BOLT], "#C9581B", (lx, base, sk)), (rule, "#C9581B", (0, base, 1))]
tx, room = sx + 71, SW - 64 - sx - 71
# two lines, both as wide as the space, hung from the top and standing on the bottom of the name
c1, w1 = line("USED CARS", g)
c2, w2 = line("BOUGHT, FIXED AND SOLD", g)
parts += [(c1, "#C9581B", (tx, base - HT * sk + H * room / w1, room / w1)), (c2, CARBON, (tx, base, room / w2))]
svg("logo_sign.svg", SW, SH, parts)


def icon(px, tile=ORANGE, letter=CARBON, bolt=IVORY):
    s = px * 8 if px >= 64 else px * 16
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    c = 0.085
    draw(im, [cut(0, 0, 1, 1, c, c * R3)], tile, (0, s), s)
    small = px <= 48
    k = s * (0.82 if small else 0.77) / HT
    at = ((s - R_EDGE * k) / 2 + s * 0.012, s * (0.91 if small else 0.885))
    r = big_r(nut=960, stem=270, hole=262, leg=330)[0] if small else R
    draw(im, r, letter, at, k)
    draw(im, [hexagon(*MID, 214 if px > 32 else 230)] if not small else [hexagon(270 + 262 - 34, HT - 480, 262 if px <= 24 else 226)], bolt, at, k)
    return im.resize((px, px), Image.LANCZOS)


if __name__ == "__main__":
    icon(256).save(os.path.join(OUT, "icon.png"))
    sizes = [16, 20, 24, 32, 40, 48, 64, 128, 256]
    ims = [icon(s) for s in sizes]
    ims[-1].save(os.path.join(OUT, "icon.ico"), sizes=[(s, s) for s in sizes], append_images=ims[:-1])
    print("logo", round(W_), "x", round(H_), "words", round(WW), "icons", sizes)
