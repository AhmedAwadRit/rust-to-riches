"""Everybody in the game: body, face, hair and clothes. The same name always gives the same person.

A face is made of a few features that are chosen here and a dozen small ones drawn from the name.
Years are real years; build is (muscle, weight), 0.5 is average; height 0.5 is average for the sex.
"""
import hashlib, re
import numpy as np
import tailor as T

S = dict
FACE = ["head/head-scale-depth-decr|incr", "head/head-scale-horiz-decr|incr", "head/head-scale-vert-decr|incr", "nose/nose-hump-decr|incr", "nose/nose-point-down|up", "nose/nose-point-width-decr|incr", "nose/nose-scale-depth-decr|incr", "nose/nose-scale-vert-decr|incr", "nose/nose-width1-decr|incr", "nose/nose-width3-decr|incr", "nose/nose-volume-decr|incr", "nose/nose-base-down|up",
        "mouth/mouth-scale-horiz-decr|incr", "mouth/mouth-scale-vert-decr|incr", "mouth/mouth-upperlip-height-decr|incr", "mouth/mouth-lowerlip-height-decr|incr", "mouth/mouth-angles-down|up", "mouth/mouth-trans-down|up", "eyes/*-eye-scale-decr|incr", "eyes/*-eye-trans-in|out", "eyes/*-eye-corner1-down|up", "eyes/*-eye-corner2-down|up", "eyes/*-eye-eyefold-down|up", "eyes/*-eye-height2-decr|incr",
        "eyebrows/eyebrows-angle-down|up", "eyebrows/eyebrows-trans-down|up", "chin/chin-width-decr|incr", "chin/chin-height-decr|incr", "chin/chin-prominent-decr|incr", "chin/chin-jaw-drop-decr|incr", "cheek/*-cheek-bones-decr|incr", "cheek/*-cheek-volume-decr|incr", "forehead/forehead-scale-vert-decr|incr", "ears/*-ear-scale-decr|incr", "ears/*-ear-wing-decr|incr", "neck/neck-scale-horiz-decr|incr"]
CAUC, AFR, ASIA = (0, 1, 0), (0, 0, 1), (1, 0, 0)
MIDEAST, INDIA, LATIN, MIXED, EASTAFR = (.1, .85, .05), (.3, .5, .2), (.3, .6, .1), (0, .45, .55), (0, .3, .7)
CAST, NAMES = {}, {}
SNEAKERS = [S(sneaker=dict(a=a, b=b, c=c)) for a, b, c in (("#e4e0d6", "#efece4", "#c9c5bb"), ("#26282d", "#e6e2d8", "#4a4c50"), ("#33456a", "#e4e0d6", "#c9c5bb"), ("#8a2f2c", "#e8e3d8", "#d8d2c4"), ("#6b6f73", "#d8d4ca", "#a9a8a2"), ("#e8e4da", "#3a4a5c", "#d5d0c4"))]


def slug(n): return re.sub(r"[^a-z]+", "_", n.lower()).strip("_")


def person(name, sex, years, race, skin, clothes, hair=None, build=(.5, .5), height=.5, face=None, spread=.42, prop=.55, **more):
    r = np.random.default_rng(int(hashlib.md5(name.encode()).hexdigest()[:8], 16)); pick = r.choice(len(FACE), 15, replace=False); extra = {FACE[i]: float(np.clip(r.normal() * spread, -.8, .8)) for i in pick}; age = .5 + (years - 25) / 130 if years >= 25 else .1875 + (years - 1) / 24 * .3125
    if years > 45: extra["eyes/*-eye-bag-decr|incr"] = .3; extra["mouth/mouth-laugh-lines-in|out"] = -.3
    extra.update(face or {}); s = slug(name); NAMES[name] = s; CAST[s] = S(shape=S(gender=sex, age=age, muscle=build[0], weight=build[1], height=.5 + (height - .5) * .62, proportions=prop, race=race, extra=extra), skin=skin, clothes=clothes, hair=hair, years=years, **more)
    if any(c["piece"] == "skirt" for c in clothes): CAST[s]["tights"] = ("#2a2422", "#1c1c20", "#5a463c")[int(r.integers(0, 3))]
    k = int(r.integers(0, 6)); c = CAST[s]  # shoes: what fits the clothes, in this person's color
    asset_, more_ = dict(shoes01=("sneaker", SNEAKERS[k]), shoes02=[("shoes04", {}), ("shoes01", S(shoe_tint="#9a7a62"))][k % 2], shoes03=[("sneaker", SNEAKERS[(k + 3) % 6]), ("shoes01", {})][k % 2], shoes04=("shoes01", S(shoe_tint=("#6d5a4a", "#8a6a50", "#5a5048")[k % 3])), shoes05=("shoes03", {}), shoes06=[("shoes04", {}), ("shoes01", S(shoe_tint="#7a4a3c"))][k % 2])[c["shoes"]]; c.update(shoes=asset_, **more_)
    CAST[s].setdefault("brows", ("eyebrow%03d" % int(r.choice([1, 4, 8, 9, 12] if sex > .5 else [2, 3, 5, 10, 11]))))


def look(r):
    """What the game needs to dress the meshes: textures and colors by material name."""
    keys = ("skin", "tint", "hair", "hair_color", "grey", "fur_color", "fur_grey", "eye", "brows", "shoes", "shoe_tint", "sneaker", "tights", "years", "frame", "frame_metal", "lens", "hat"); d = {k: r[k] for k in keys if r.get(k) is not None}
    d["cloth"] = {c.get("as", c["piece"]): {k: v for k, v in dict(c, tex=c["piece"]).items() if k not in ("piece", "cut", "as", "bare")} for c in r["clothes"]}; return d


# ---------------------------------------------------------------- the wardrobe: garments with the right cloth, any color
def dull(h, k=.72):
    """Blue cloth looks bluer outdoors than on a color card."""
    c = [int(h[i:i + 2], 16) for i in (1, 3, 5)]; g = sum(c) / 3; return "#%02x%02x%02x" % tuple(int(g + (x - g) * k) for x in c)


def jeans(a="#3d5678", slim=False, worn=.35): return S(piece="jeans_slim" if slim else "jeans", a=dull(a), b="#8a6238", weave="twill", worn=worn)
def trousers(a="#3b3a3c"): return S(piece="trousers", a=a, weave="plain", rough=.88)
def skirt(a="#3a3d44"): return S(piece="skirt", a=a, weave="plain", cut=[T.even_hem(.10)])
def dungarees(a="#2f4468"): return S(piece="dungarees", a=dull(a), b="#b8bcc0", weave="twill", worn=.5, cut=[T.thicker(.004)])
def tee(a, b=None, slim=False, under=False): return S(piece="tee_under" if under else "tee_slim" if slim else "tee", a=a, b=b or a, c=b or a, weave="plain", rough=.95, bare=2)
def polo(a, b=None): return S(piece="polo", a=a, b=b or a, c="#e8e4da", weave="plain", rough=.95, bare=2, cut=[T.collar(.034, fold=True)])
def sweater(a, b=None): return S(piece="sweater", a=a, b=b or a, weave="knit", rough=.97, fuzz=.12, cut=[T.thicker(.003, cuff=.004, hem=.006)])
def turtleneck(a): return S(piece="sweater", a=a, b=a, weave="knit", rough=.97, fuzz=.12, cut=[T.thicker(.002), T.collar(.052, .003)])
def cardigan(a, b=None, button="#3a2a1c"): return S(piece="cardigan", a=a, b=b or a, c=button, weave="knit", rough=.97, fuzz=.14, cut=[T.thicker(.005, cuff=.004, hem=.006)])
def fleece(a, b="#24282d"): return S(piece="fleece", a=a, b=b, c="#8f9498", weave="fleece", rough=1.0, fuzz=.35, cut=[T.thicker(.008, cuff=.005, hem=.008), T.collar(.055, .008, .010)])
def track(a, b, c="#ece7dc"): return S(piece="track", a=a, b=b, c=c, weave="nylon", rough=.45, cut=[T.thicker(.012, cuff=.012, hem=.016), T.collar(.048, .009, .012)])
def track_pants(a, b="#ece7dc", c=None): return S(piece="track_pants", a=a, b=b, c=c or a, weave="nylon", rough=.45, cut=[T.thicker(.005)])
def shirt(a, b=None, button="#e6e2d8"): return S(piece="shirt", a=a, b=b or a, c=button, weave="plain")
def flannel(a, b, c="#e8e0cc", size=15.0): return S(piece="shirt", a=a, b=b, c=c, check=1.0, check_size=size, weave="twill", rough=.97, fuzz=.08, cut=[T.thicker(.003)])
def blouse(a, b=None, button="#efebe2"): return S(piece="blouse", a=a, b=b or a, c=button, weave="plain", rough=.8)
def jacket(a, inner=None, stripe=None, leather=False, wax=False):
    return [S(piece="jacket", a=a, weave="plain" if not leather else "nylon", rough=.42 if leather else .62 if wax else .9, worn=.3 if wax or leather else .12), S(piece="jacket_shirt", a=inner or "#d8d2c4", b=stripe or inner or "#d8d2c4", c="#e8e4da", weave="plain")]
def gilet(a, under): return [S(piece="jacket", a=a, weave="nylon", rough=.6, cut=[T.no_sleeves]), under]
def blazer(a, shirt_="#e9e4da", tie="#6b2430"): return S(piece="blazer", a=a, b=shirt_, c=tie, weave="plain", rough=.88)


BROWN, DARK, BLACK, BLOND, GINGER, GREY, WHITE, CHEST = "#3a2618", "#231812", "#15110f", "#b08d5b", "#8a4420", "#77736d", "#c9c5bd", "#54331f"
ORG, BLK, TAN = "shoes02", "shoes01", "shoes04"
cap = lambda a, b=None, c=None: S(a=a, b=b or a, c=c or a, weave="twill", worn=.2)
flatcap = lambda a: S(a=a, b="#2c2722", weave="plain", rough=.98, fuzz=.1)
beanie = lambda a: S(a=a, b=a, weave="knit", rough=1.0, fuzz=.2)
F = lambda **k: {n.replace("__", "/").replace("_", "-"): v for n, v in k.items()}

# ---- the rival
person("Rico Valdane", 1, 44, CAUC, "mid_caucasian_male", [blazer("#4B2A66", "#E9E4DA", "#B98A2F"), trousers("#2A2730")], "short04", (.55, .58), .52, hair_color="#1c1613", eye="brown", shoes="shoes02", brows="eyebrow012",
       face={"head/head-square": .5, "chin/chin-width-decr|incr": .4, "nose/nose-hump-decr|incr": .5, "nose/nose-scale-depth-decr|incr": .35, "cheek/*-cheek-bones-decr|incr": .4, "mouth/mouth-scale-horiz-decr|incr": .3, "eyes/*-eye-height2-decr|incr": -.4, "eyebrows/eyebrows-angle-down|up": .4})
# ---- sellers: moving house
person("Dana Okafor", 0, 38, AFR, "mid_african_female", [sweater("#3c7f8c"), jeans("#34486a", True)], "ponytail01", (.5, .6), .5, hair_color=BLACK, eye="brown", shoes="shoes06")
person("Milo Petrescu", 1, 33, CAUC, "young_caucasian_male", [tee("#3c7f8c", "#2d6370"), jeans()], "short01", (.6, .48), .62, hair_color=BROWN, eye="brown", shoes="shoes03", extra=[T.growth("full", .004)])
person("Priya Raman", 0, 35, INDIA, "mid_asian_female", [cardigan("#3c7f8c"), jeans("#2b3650", True)], "braid01", (.45, .5), .38, tint="#c9a58c", hair_color=BLACK, eye="brown", shoes="shoes06")
person("Jules Haddad", 1, 29, MIDEAST, "young2_caucasian_male", [flannel("#3c7f8c", "#22464e"), jeans("#4a5a72")], "short03", (.42, .42), .46, tint="#ecd2bb", hair_color=DARK, eye="brownlight", shoes="shoes01")
# ---- sellers: traders
person("Rhea Stanton", 0, 47, CAUC, "mid_caucasian_female", [*jacket("#7a2f35", "#1f1f24", leather=True), trousers("#26262b")], "bob01", (.5, .45), .6, hair_color="#4a1f17", eye="green", shoes="shoes06")
person("Bev Costigan", 0, 56, CAUC, "mid_caucasian_female", [*jacket("#7a2f35"), jeans("#2f3d57", True)], "bob02", (.45, .66), .42, hair_color="#c9a877", eye="blue", shoes="shoes06",
       face={"head/head-round": .4, "nose/nose-point-width-decr|incr": .3, "mouth/mouth-upperlip-height-decr|incr": -.4, "eyes/*-eye-bag-decr|incr": .4, "neck/neck-double-decr|incr": .3})
person("Len Marchetti", 1, 59, CAUC, "old_caucasian_male", [polo("#7a2f35", "#4e1b20"), trousers("#4a453e")], "short04", (.45, .82), .4, hair_color=GREY, grey=.5, eye="brown", shoes="shoes02", extra=[T.growth("moustache", .007), T.glasses(.054, .044)], frame="#b8923f", frame_metal=True, fur_color="#8d877e")
person("Sol Abramian", 1, 52, MIDEAST, "mid_caucasian_male", [*jacket("#7a2f35", "#2b2b30", "#4a4a52"), trousers("#2e2c2c")], "short04", (.55, .64), .48, tint="#f0d8c2", hair_color=DARK, grey=.35, eye="brown", shoes="shoes02", extra=[T.growth("full", .006)], fur_grey=.4)
# ---- sellers: clearing out an estate
person("Ines Kowalczyk", 0, 44, CAUC, "mid_caucasian_female", [blouse("#8c8f6a"), skirt("#3f3a36")], "short03", (.45, .46), .55, hair_color=CHEST, eye="grey", shoes="shoes05")
person("Tomas Bright", 1, 36, MIXED, "young_african_male", [sweater("#8c8f6a", "#6d7050"), trousers("#4b4640")], None, (.45, .48), .6, tint="#ffe2c8", hair_color=BLACK, eye="brown", shoes="shoes02", extra=[T.glasses(.048, .040, square=2.0), T.growth("scalp", .010, 7)], frame="#1b1614")
person("Ruth Adeyemi", 0, 66, AFR, "old_african_female", [cardigan("#8c8f6a", "#77795a"), skirt("#4d4238")], None, (.4, .66), .35, hair_color="#8f8b85", eye="brown", shoes="shoes05", extra=[T.growth("scalp", .020, 8), T.glasses(.050, .040)], frame="#5a2d22", fur_grey=.7, fur_color="#4a4642")
person("Oskar Lind", 1, 71, CAUC, "old_caucasian_male", [cardigan("#8c8f6a", "#6f7254"), trousers("#5b554b")], None, (.35, .42), .58, eye="lightblue", shoes="shoes02", extra=[T.growth("horseshoe", .010, 6), T.glasses(.052, .038)], frame="#a08a5a", frame_metal=True, fur_color="#b8b4ac", fur_grey=.6, hair_color=GREY)
# ---- sellers: kids
person("Dex Moreau", 1, 20, AFR, "young_african_male", [track("#d9a12f", "#26262c"), jeans("#5a7394")], None, (.5, .4), .62, hair_color=BLACK, eye="brown", shoes="shoes01", hat=cap("#26262c", "#d9a12f"), extra=[T.hat("cap"), T.growth("fade", .005)])
person("Kiki Tanaka", 0, 19, ASIA, "young_asian_female", [tee("#d9a12f", "#2b2b30", True), jeans("#6a86a8", True, .6)], "ponytail01", (.45, .42), .35, hair_color=BLACK, eye="brown", shoes="shoes01", hat=cap("#31435e", "#31435e"), extra=[T.hat("cap")])
person("Bram Solberg", 1, 20, CAUC, "young_caucasian_male", [fleece("#d9a12f", "#2f4a43"), jeans("#48607e")], "short02", (.45, .55), .7, hair_color=BLOND, eye="blue", shoes="shoes03", hat=beanie("#2f4a43"), extra=[T.hat("beanie")])
person("Nico Ferrante", 1, 18, CAUC, "young2_caucasian_male", [tee("#d9a12f", "#d9a12f"), track_pants("#2a2f3c", "#d9a12f")], "short01", (.4, .38), .48, hair_color=DARK, eye="brown", shoes="shoes01", hat=cap("#8b2a2a", "#e8e2d4"), extra=[T.hat("cap", 0)])
# ---- sellers: commuters
person("Carla Benning", 0, 39, CAUC, "mid_caucasian_female", [blouse("#4b5d86", "#6f80a6"), trousers("#2d2f36")], "short03", (.45, .52), .5, hair_color="#6b4326", eye="bluegreen", shoes="shoes05")
person("Hugh Sato", 1, 46, ASIA, "mid_asian_male", [blazer("#33405e", "#dfe3e8", "#4b5d86"), trousers("#33384a")], "short01", (.42, .5), .45, hair_color=BLACK, grey=.2, eye="brown", shoes="shoes02", extra=[T.glasses(.050, .034, square=3.2)], frame="#8c8f94", frame_metal=True)
person("Amira Nassar", 0, 31, MIDEAST, "young2_caucasian_female", [*jacket("#4b5d86", "#e2dccf"), trousers("#2f2c30")], "long01", (.45, .45), .48, tint="#ecd0b8", hair_color=DARK, eye="brown", shoes="shoes05")
person("Pat Lindqvist", .35, 54, CAUC, "mid_caucasian_female", [fleece("#4b5d86", "#39466a"), jeans("#3b4a63")], "short03", (.5, .56), .55, hair_color="#8f8a82", grey=.5, eye="lightblue", shoes="shoes03")
# ---- sellers: farmers
person("Walt Hennigan", 1, 68, CAUC, "old_caucasian_male", [dungarees("#3d4f66"), flannel("#5f6f4a", "#2f3a28")], "short02", (.55, .62), .5, hair_color=WHITE, eye="blue", shoes="shoes04", hat=flatcap("#5a5140"), extra=[T.hat("flat"), T.growth("full", .012, 6)], fur_color="#bdb8ae", fur_grey=.6)
person("Greta Moss", 0, 63, CAUC, "old_caucasian_female", [*jacket("#46523a", "#b9a98a", wax=True), jeans("#3a4250")], "bob02", (.5, .55), .45, hair_color="#a8a298", eye="green", shoes="shoes04", hat=beanie("#6b3b34"), extra=[T.hat("beanie")])
person("Eli Yoder", 1, 37, CAUC, "mid_caucasian_male", [dungarees("#2f3b4d"), shirt("#5f6f4a")], "short02", (.68, .5), .6, hair_color=GINGER, eye="grey", shoes="shoes04", hat=flatcap("#3a3a36"), extra=[T.hat("flat"), T.growth("full", .015, 6)], fur_color="#7a4020")
person("Svea Dahl", 0, 48, CAUC, "mid_caucasian_female", [*gilet("#5f6f4a", flannel("#a33c30", "#4a1c1a")), jeans("#3d5270")], "ponytail01", (.58, .52), .62, hair_color="#a58a62", eye="lightblue", shoes="shoes04", hat=cap("#4c5a3c", "#e2dac6"), extra=[T.hat("cap")])
# ---- buyers: students
person("Theo Marsh", 1, 22, AFR, "young_african_male", [sweater("#c65b7c", "#8f3d58"), jeans("#4a6285")], None, (.42, .38), .62, hair_color=BLACK, eye="brown", shoes="shoes01", brows="eyebrow009", extra=[T.growth("scalp", .024, 10)], face={"head/head-oval": .5, "ears/*-ear-wing-decr|incr": .4, "neck/neck-scale-horiz-decr|incr": -.2})
person("Lina Farouk", 0, 21, MIDEAST, "young_caucasian_female", [sweater("#c65b7c"), jeans("#5c7698", True, .6)], "long01", (.42, .44), .4, tint="#e8cbb0", hair_color=DARK, eye="brown", shoes="shoes01")
person("Sam Oduya", 1, 23, AFR, "young_african_male", [flannel("#c65b7c", "#5a2438"), jeans("#2e3a52")], None, (.55, .45), .55, tint="#d8c4b8", hair_color=BLACK, eye="brown", shoes="shoes03", extra=[T.growth("fade", .007, 6), T.growth("goatee", .003, 4)])
person("Bea Novak", 0, 20, CAUC, "young2_caucasian_female", [tee("#c65b7c", "#f0e6da", True), jeans("#7089a8", True, .7)], "bob01", (.42, .5), .45, hair_color="#7a2f22", eye="green", shoes="shoes03")
# ---- buyers: families
person("Noor Bakker", 0, 36, MIDEAST, "mid_caucasian_female", [fleece("#5a7ea8", "#2c3e58"), jeans("#3d5070", True)], "ponytail01", (.5, .56), .55, tint="#efd6c0", hair_color=BROWN, eye="brownlight", shoes="shoes03")
person("Greg Tillman", 1, 42, CAUC, "mid_caucasian_male", [polo("#5a7ea8", "#38567a"), S(jeans("#4d678a"))], "short02", (.45, .74), .55, hair_color="#6e4c2c", eye="blue", shoes="shoes03")
person("Yusra Demir", 0, 34, MIDEAST, "young2_caucasian_female", [blouse("#5a7ea8", "#dfe6ee"), jeans("#2f3f5c", True)], "braid01", (.45, .52), .42, tint="#f2dcc8", hair_color=BROWN, eye="green", shoes="shoes06")
person("Anneke Vos", 0, 39, CAUC, "mid_caucasian_female", [sweater("#5a7ea8", "#e4dccb"), jeans("#40587c", True)], "ponytail01", (.5, .48), .72, hair_color="#c2a06a", eye="blue", shoes="shoes03")
# ---- buyers: with an uncle
person("Marta", 0, 27, CAUC, "young_caucasian_female", [sweater("#7d6a58", "#5c4d40"), jeans("#4a648a", True)], "short03", (.45, .48), .5, hair_color=CHEST, eye="brown", shoes="shoes03")
person("Uncle Joe", 1, 63, CAUC, "old_caucasian_male", [*jacket("#6d6257", "#8f9aa5", wax=True), trousers("#3f3d3a")], "short02", (.5, .7), .45, hair_color=GREY, grey=.6, eye="grey", shoes="shoes04", hat=flatcap("#4b453c"), extra=[T.hat("flat"), T.growth("moustache", .009, 6)], fur_color="#8d877e", fur_grey=.4)
person("Dev", 1, 26, INDIA, "young_asian_male", [fleece("#50606b", "#2a3238"), jeans("#3f5678")], "short01", (.45, .45), .5, tint="#c49f84", hair_color=BLACK, eye="brown", shoes="shoes01")
person("Uncle Raj", 1, 59, INDIA, "mid_asian_male", [cardigan("#6d6257", "#544a40"), trousers("#3a3632")], None, (.42, .68), .4, tint="#bd987c", hair_color=GREY, eye="brown", shoes="shoes02", extra=[T.growth("horseshoe", .010, 6), T.growth("moustache", .008, 6), T.glasses(.053, .043)], frame="#3a2416", fur_color="#6e6862", fur_grey=.5)
person("Hana", 0, 24, ASIA, "young_asian_female", [cardigan("#a8746a", "#8a5a52"), skirt("#3a3f4c")], "bob01", (.42, .44), .42, hair_color=BLACK, eye="brown", shoes="shoes05")
person("Uncle Emil", 1, 67, CAUC, "old_caucasian_male", [cardigan("#6d6257", "#6d6257"), trousers("#4c463e")], None, (.38, .5), .55, eye="ice", shoes="shoes02", hair_color=WHITE, hat=flatcap("#63594a"), extra=[T.hat("flat"), T.growth("horseshoe", .009, 5), T.growth("goatee", .009, 6)], fur_color="#c4c0b8", fur_grey=.5)
person("Chris", 1, 30, CAUC, "young2_caucasian_male", [shirt("#7c8a92"), jeans("#3b4c68")], "short01", (.5, .5), .58, hair_color="#6b4a2c", eye="bluegreen", shoes="shoes03")
person("Uncle Stan", 1, 61, CAUC, "old_caucasian_male", [*gilet("#6d6257", flannel("#7a4a34", "#33241c")), jeans("#38465c")], "short02", (.6, .76), .52, hair_color=GREY, grey=.5, eye="blue", shoes="shoes04", hat=cap("#3e4a3c", "#d8d0be"), extra=[T.hat("cap"), T.growth("full", .005, 4)], fur_color="#8f8a82", fur_grey=.6)
# ---- buyers: drivers
person("Remy Laurent", 1, 33, CAUC, "young_caucasian_male", [track("#b8402f", "#23252b"), track_pants("#23252b", "#b8402f")], "short04", (.58, .42), .55, hair_color=DARK, eye="brown", shoes="shoes01")
person("Tess Okonkwo", 0, 29, AFR, "young_african_female", [*jacket("#b8402f", "#1e1f24", leather=True), jeans("#20242e", True, .1)], None, (.58, .42), .62, hair_color=BLACK, eye="brown", shoes="shoes06", extra=[T.growth("fade", .009, 7)])
person("Hiro Matsuda", 1, 27, ASIA, "young_asian_male", [track("#b8402f", "#e6e1d6", "#23252b"), jeans("#2b3650")], "short03", (.48, .4), .5, hair_color=BLACK, eye="brown", shoes="shoes01")
person("Zane Whitlock", 1, 25, CAUC, "young2_caucasian_male", [tee("#b8402f", "#1f2024"), jeans("#6d87a6", worn=.7)], "short04", (.62, .42), .66, hair_color="#8a6a3e", eye="ice", shoes="shoes03")
# ---- buyers: trade
person("Bo Lindgren", 1, 46, CAUC, "mid_caucasian_male", [dungarees("#38485e"), tee("#d1762c")], "short02", (.68, .62), .62, hair_color="#a58553", eye="lightblue", shoes="shoes04", hat=cap("#38485e", "#d1762c"), extra=[T.hat("cap"), T.growth("full", .004, 4)], fur_color="#94703f")
person("Marisol Vega", 0, 38, LATIN, "mid_caucasian_female", [dungarees("#2f3a4c"), tee("#d1762c")], "ponytail01", (.6, .54), .4, tint="#e2bfa2", hair_color=BLACK, eye="brown", shoes="shoes04", hat=cap("#4c4a44", "#4c4a44"), extra=[T.hat("cap")])
person("Finn Gallagher", 1, 53, CAUC, "mid_caucasian_male", [fleece("#d1762c", "#3a3d42"), trousers("#4a4a48")], "short02", (.58, .7), .48, tint="#ffe8e0", hair_color=GINGER, grey=.3, eye="green", shoes="shoes04", hat=cap("#3a3d42", "#3a3d42"), extra=[T.hat("cap"), T.growth("moustache", .009, 6)], fur_color="#8a4a26", fur_grey=.25)
person("Abdi Warsame", 1, 41, EASTAFR, "mid_african_male", [*jacket("#8f5a2c", "#d8cdb8", wax=True), jeans("#2c3444")], None, (.45, .32), .7, hair_color=BLACK, eye="brown", shoes="shoes04", hat=cap("#d1762c", "#d1762c"), extra=[T.hat("cap"), T.growth("goatee", .005, 4), T.growth("fade", .004, 4)])
# ---- buyers: flippers
person("Jo Tremblay", 0, 37, CAUC, "young_caucasian_female", [*jacket("#2f3b45", "#c9c3b6", leather=True), jeans("#232a38", True, .1)], "short03", (.55, .44), .58, hair_color="#2b1d15", eye="grey", shoes="shoes06")
person("Vic Sandoval", 1, 43, LATIN, "mid_caucasian_male", [*jacket("#2f3b45", "#5b1f22", leather=True), trousers("#232326")], "short04", (.6, .55), .46, tint="#e6c4a8", hair_color=BLACK, eye="brown", shoes="shoes02", extra=[T.growth("goatee", .004, 4)])
person("Cass Merriweather", 0, 34, MIXED, "young_african_female", [turtleneck("#2f3b45"), trousers("#1f2126")], "bob01", (.5, .48), .6, tint="#ffe0c6", hair_color=BLACK, eye="brownlight", shoes="shoes06")
# ---- buyers: collectors
person("Augustin Vale", 1, 64, CAUC, "old_caucasian_male", [blazer("#394a3f", "#ece6d8", "#7a5a2c"), trousers("#5a5348")], "short04", (.4, .5), .62, hair_color=WHITE, grey=.3, eye="blue", shoes="shoes02", extra=[T.glasses(.046, .042, square=2.0)], frame="#a88a4a", frame_metal=True)
person("Philippa Thorne", 0, 58, CAUC, "old_caucasian_female", [*jacket("#394a3f", "#e8e0ce", "#9fb0a4", wax=True), trousers("#6a604e")], "bob02", (.42, .42), .68, hair_color="#b9b4aa", eye="ice", shoes="shoes06")
person("Kenji Arakawa", 1, 55, ASIA, "old_asian_male", [turtleneck("#394a3f"), trousers("#2b2c2e")], "short01", (.45, .46), .48, hair_color=GREY, grey=.6, eye="brown", shoes="shoes02", extra=[T.glasses(.050, .042, .0026, 2.4)], frame="#15130f")
# ---- the auction yard
person("Nadia Brandt", 0, 43, CAUC, "mid_caucasian_female", [dungarees("#34455c"), sweater("#2f5d8a")], "ponytail01", (.62, .5), .56, hair_color="#8f7046", eye="grey", shoes="shoes04")
person("Walt Pruitt", 1, 62, CAUC, "old_caucasian_male", [*jacket("#8a6a3a", "#c2b8a0", wax=True), jeans("#3d4c62")], "short02", (.5, .72), .46, hair_color=GREY, eye="brown", shoes="shoes04", hat=cap("#6b5a3a", "#6b5a3a"), extra=[T.hat("cap"), T.growth("moustache", .010, 6)], fur_color="#a39c90", fur_grey=.4)
person("Cleo Marsh", 0, 33, MIXED, "young_african_female", [blazer("#3b3f4a", "#e4e0d6", "#3b3f4a"), trousers("#2a2c33")], None, (.45, .46), .6, tint="#ffe6d0", hair_color=BLACK, eye="brown", shoes="shoes06", extra=[T.growth("fade", .012, 8), T.glasses(.050, .034, square=3.0)], frame="#7a2430")
person("Teo Varga", 1, 36, CAUC, "young_caucasian_male", [sweater("#b0432f", "#7a2c20"), jeans("#5a6f8c")], "short03", (.5, .52), .55, hair_color=BROWN, eye="brownlight", shoes="shoes03", extra=[T.growth("full", .005, 4)])
person("Gus Ferrante", 1, 57, CAUC, "mid_caucasian_male", [*gilet("#4b1f19", shirt("#d9d2c0")), trousers("#38342f")], "short02", (.5, .8), .42, hair_color=GREY, grey=.4, eye="brown", shoes="shoes02", hat=flatcap("#4b1f19"), extra=[T.hat("flat"), T.growth("full", .007, 5)], fur_color="#77706a", fur_grey=.45)
# ---- orders
person("Marguerite Osei", 0, 51, AFR, "mid_african_female", [blouse("#e6dfcf"), trousers("#6a6258")], None, (.5, .7), .42, hair_color=BLACK, eye="brown", shoes="shoes03", hat=beanie("#e6dfcf"), extra=[T.hat("beanie")])
person("Desmond Achterberg", 1, 56, CAUC, "old_caucasian_male", [sweater("#3d6b8f", "#2f5472"), trousers("#4a4c50")], "short04", (.4, .56), .58, hair_color="#8a8378", grey=.4, eye="blue", shoes="shoes02", extra=[T.glasses(.054, .042)], frame="#4a3220")
person("Wren Halloran", 0, 41, CAUC, "mid_caucasian_female", [*gilet("#5f7048", sweater("#b7a98c")), jeans("#42536b")], "braid01", (.55, .46), .5, hair_color=GINGER, eye="green", shoes="shoes04", hat=beanie("#8a5a34"), extra=[T.hat("beanie")])
person("Imre Falk", 1, 40, CAUC, "mid_caucasian_male", [turtleneck("#24272c"), jeans("#1f232b", worn=.1)], "ponytail01", (.42, .44), .66, hair_color="#4a3422", eye="grey", shoes="shoes02", extra=[T.glasses(.047, .043, .0024, 2.0), T.growth("full", .005, 5)], frame="#17130f")
person("Tamsin Reyes", 0, 28, LATIN, "young_caucasian_female", [track("#c96a2b", "#2b3038"), track_pants("#2b3038", "#c96a2b")], "short03", (.55, .4), .5, tint="#e4c0a2", hair_color=DARK, eye="brown", shoes="shoes01")
person("Odd Lindqvist", 1, 34, CAUC, "young2_caucasian_male", [*jacket("#26232a", "#7b3f8c", leather=True), jeans("#262a33", worn=.2)], "long01", (.42, .36), .74, hair_color="#a88a5c", eye="ice", shoes="shoes04", extra=[T.growth("goatee", .006, 5)], fur_color="#8d6c3c")
person("Halina Brandt", 0, 60, CAUC, "old_caucasian_female", [cardigan("#a9b7a0", "#93a28a", "#ece6d8"), skirt("#5a5f66")], "short03", (.4, .56), .42, hair_color="#b5afa5", eye="grey", shoes="shoes05", extra=[T.glasses(.050, .038)], frame="#8a6a5a")
person("Kit Moreno", .55, 26, LATIN, "young2_caucasian_male", [track("#b5302a", "#e8e2d4", "#22262e"), jeans("#38485f")], "short03", (.52, .42), .5, tint="#e6c4a6", hair_color=BLACK, eye="brown", shoes="shoes01", hat=cap("#b5302a", "#e8e2d4", "#22262e"), extra=[T.hat("cap")])
person("Solveig Tran", 0, 30, (.55, .45, 0), "young_asian_female", [blouse("#d9c3cf"), skirt("#4a4450")], "ponytail01", (.42, .42), .52, hair_color=DARK, eye="brown", shoes="shoes05")
person("August Delacroix", 1, 69, MIXED, "old_african_male", [blazer("#2d3440", "#efe9dc", "#7a2f35"), trousers("#2d3440")], None, (.42, .5), .6, tint="#fff0e0", hair_color="#a29d95", eye="brown", shoes="shoes02", extra=[T.growth("scalp", .009, 6), T.growth("moustache", .008, 6)], fur_color="#8f8a82", fur_grey=.6)

# Who stands in for a name nobody knows, by the kind of hair asked for.
KIN = {k: [slug(n) for n in v] for k, v in dict(bun=["Dana Okafor", "Anneke Vos", "Noor Bakker", "Priya Raman", "Milo Petrescu"], slick=["Len Marchetti", "Rhea Stanton", "Vic Sandoval", "Desmond Achterberg", "Jo Tremblay"], short=["Carla Benning", "Pat Lindqvist", "Chris", "Tomas Bright", "Teo Varga", "Halina Brandt"],
                                               cap=["Walt Pruitt", "Greta Moss", "Bram Solberg", "Bo Lindgren", "Uncle Stan", "Marisol Vega"], any=["Chris", "Marta", "Carla Benning", "Greg Tillman", "Hugh Sato", "Dana Okafor"]).items()}
CROWD = [slug(n) for n in ("Chris", "Marta", "Carla Benning", "Greg Tillman", "Hugh Sato", "Dana Okafor", "Lina Farouk", "Sam Oduya", "Uncle Joe", "Amira Nassar", "Teo Varga", "Pat Lindqvist", "Anneke Vos", "Uncle Emil", "Hana", "Milo Petrescu")]
