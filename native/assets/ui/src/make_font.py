"""Builds hex_sign.ttf, the lettering of the logo as a font, for signs in the world and names in menus.   python make_font.py"""
import os
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from letters import SPACE, TIGHT, area, bearing, glyphs

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "hex_sign.ttf"))
NAMES = {".": "period", ",": "comma", ":": "colon", "'": "quotesingle", "-": "hyphen", "/": "slash", "!": "exclam", "&": "ampersand", "$": "dollar", "?": "question",
         **{str(i): n for i, n in enumerate("zero one two three four five six seven eight nine".split())}}
nm = lambda ch: NAMES.get(ch, ch)
g = glyphs()
order = [".notdef", "space"] + [nm(c) for c in g]
cmap = {32: "space", 160: "space", 0x2019: "quotesingle", 0x2013: "hyphen", 0x2212: "hyphen"}
glyf, hmtx = {}, {}
for name in (".notdef", "space"):
    glyf[name] = TTGlyphPen(None).glyph()
    hmtx[name] = (SPACE, 0)
for ch, (w, cs) in g.items():
    l, r = round(bearing(ch, 0)), round(bearing(ch, 1))
    pen = TTGlyphPen(None)
    for i, c in enumerate(cs):
        # outside runs clockwise, holes the other way
        solid = i == 0 or ch in ":$!?"
        if (area(c) < 0) != solid:
            c = c[::-1]
        pen.moveTo((round(c[0][0]) + l, round(c[0][1])))
        for x, y in c[1:]:
            pen.lineTo((round(x) + l, round(y)))
        pen.closePath()
    glyf[nm(ch)] = pen.glyph()
    hmtx[nm(ch)] = (round(w) + l + r, 0)
    cmap[ord(ch)] = nm(ch)
    cmap[ord(ch.lower())] = nm(ch)
fb = FontBuilder(1000, isTTF=True)
fb.setupGlyphOrder(order)
fb.setupCharacterMap(cmap)
fb.setupGlyf(glyf)
fb.setupHorizontalMetrics({n: (a, fb.font["glyf"][n].xMin if fb.font["glyf"][n].numberOfContours else 0) for n, (a, _) in hmtx.items()})
fb.setupHorizontalHeader(ascent=820, descent=-160)
fb.setupNameTable({"familyName": "Hex Sign", "styleName": "Regular", "uniqueFontIdentifier": "HexSign-Regular-1.0", "fullName": "Hex Sign", "psName": "HexSign-Regular", "version": "Version 1.000",
                   "copyright": "Drawn for Rust to Riches, 2026.", "description": "Capitals and figures from straight strokes and one angle, the 60 degrees of a bolt head."})
fb.setupOS2(sTypoAscender=820, sTypoDescender=-160, sTypoLineGap=0, usWinAscent=820, usWinDescent=160, sCapHeight=700, sxHeight=700, usWeightClass=800)
fb.setupPost()
rules = "\n".join(f"  pos {nm(p[0])} {nm(p[1])} -{v};" for p, v in TIGHT.items())
addOpenTypeFeaturesFromString(fb.font, "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\nfeature kern {\n" + rules + "\n} kern;")
fb.save(OUT)
print("saved", OUT, len(order), "glyphs")
