"""Where each road lives in the road mask (8192 x 4096, 3 cm per pixel). Each strip is 11.16 m across, so one texture holds every patch, crack, line and oil trail in town.
Channels: R patch (0 = old surface, 1 = new), G distance to the nearest crack or joint (0.5 = on it... 1 = far), B distance to paint (above 0.5 = painted), A dirt and oil."""
import numpy as np
W, H, PX, ROW = 8192, 4096, .03, 372
SEG = [('harbor_road', 0, 225, 0, 60), ('harbor_road', 225, 450, 1, 60), ('railside', 0, 160, 2, 60), ('railside', 160, 320, 3, 60), ('ropewalk_bends', 0, 150, 4, 60), ('ropewalk_bends', 150, 293.2, 5, 60),
       ('caulkers_row', 0, 137, 6, 60), ('caulkers_row', 137, 274, 7, 60), ('customs_hill', 0, 217, 8, 60), ('market_street', 0, 112, 9, 60), ('slip_lane', 0, 116.3, 9, 4000), ('farm_track', 0, 20, 10, 60)]
def seg_of(road, q):
    """Index in SEG for distances q (their middle)."""
    out = np.zeros(len(q), int)
    for i, (r, a, b, *_) in enumerate(SEG):
        if r == road: out[(q >= a - 1e-6) & ((q <= b + 1e-6) | (i + 1 < len(SEG) and SEG[i + 1][0] != road) | (i + 1 == len(SEG)))] = i
    return out
def uv(i, q, lat):
    """Texture coordinates of points of segment i (array)."""
    a = np.array([s[1] for s in SEG], float)[i]; row = np.array([s[3] for s in SEG])[i]; c = np.array([s[4] for s in SEG])[i]
    return np.stack([(c + (q - a) / PX) / W, (row * ROW + ROW / 2 + np.clip(lat, -5.4, 5.4) / PX) / H], 1)
