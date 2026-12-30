"""Draws the small pictures of the Quarry that differ from the shared ones. Instruments, tire and letters are the Hauler's with other colors; plate, type plate, stickers and seat cloth are its own."""
import os, shutil, numpy as np
import hauler_textures as H
from hauler_textures import *
H.OUT = OUT = os.path.join(os.path.dirname(H.OUT), 'quarry'); os.makedirs(OUT, exist_ok=True); H.OR = (212, 178, 62); H.CR = (226, 226, 208)
def plate():
    W, H_ = 1024, 217; im = Image.new('RGB', (W, H_), (228, 226, 214)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, W - 9, H_ - 9), 16, outline=(25, 25, 28), width=6); d.rectangle((20, 20, 92, H_ - 21), fill=(196, 92, 40)); text(d, (56, 160), 'CM', F(44), (240, 236, 222)); p = [(56 + 24 * math.sin(a), 78 - 24 * math.cos(a)) for a in np.arange(6) * math.pi / 3]; d.polygon(p, outline=(240, 236, 222), width=5); text(d, (560, H_ / 2 + 4), 'QR 4417 S', F(168), (22, 23, 26)); save(im.resize((512, 108), Image.LANCZOS), 'plate')
def labels():
    im = Image.new('RGB', (512, 130), (176, 176, 172)); d = ImageDraw.Draw(im); [text(d, (22, y), t, F(s), (28, 28, 30), 'lm') for y, t, s in ((26, 'STALLARD MOTOR WORKS', 34), (66, 'ST4 QR41X 00 207513', 34), (104, 'QUARRY 4x4   2060 kg   960 / 1240', 24))]; save(im.resize((256, 65), Image.LANCZOS), 'label_vin')
    W, H_ = 1024, 640; im = Image.new('RGB', (W, H_), (226, 218, 196)); d = ImageDraw.Draw(im); K = (32, 28, 24); d.rectangle((0, 0, W, 84), fill=(72, 82, 48)); text(d, (30, 43), 'SERVICE   QUARRY 4x4', F(56), (246, 238, 218), 'lm'); text(d, (W - 30, 43), 'STALLARD', F(44), (246, 238, 218), 'rm')
    for i, (a, b) in enumerate((('ENGINE OIL  15W-40', '3.5 L'), ('COOLANT  -25 C', '7.0 L'), ('AXLES, TRANSFER CASE  80W-90', '4.6 L'), ('AFTER EVERY RIVER', 'ALL OF IT'))): text(d, (30, 116 + i * 53), a, F(42), K, 'lm'); text(d, (W - 30, 116 + i * 53), b, F(42), K, 'rm'); d.line([(30, 143 + i * 53), (W - 30, 143 + i * 53)], fill=(152, 142, 120), width=2)
    d.rectangle((0, 320, W, H_), fill=(232, 228, 214)); d.rectangle((0, 320, W, 408), fill=(44, 50, 34)); text(d, (W / 2, 366), '235/75 R 15    TIRES COLD', F(58), (240, 234, 220))
    for i, r in enumerate((('', 'FRONT', 'REAR'), ('ROAD', '1.9 bar', '2.0 bar'), ('SAND', '1.2 bar', '1.2 bar'))):
        for j, t in enumerate(r): text(d, ((170, 480, 810)[j], 446 + i * 68), t, F(58), K)
    save(im.resize((512, 256), Image.LANCZOS), 'label_notes')
def cloth():
    """Seat cloth, 16 cm repeat: brown canvas with a loose check in olive and cream."""
    n = 512; y, x = np.mgrid[0:n, 0:n]; r = np.random.default_rng(83); w = ((x // 4 + y // 4) % 2) * .5 + ((y // 4) % 4 == 0) * .25; base = np.array([.170, .112, .066]) * (1 + .34 * w)[..., None] * (1 + .30 * (r.random((n, n, 1)) - .5)); th = ((x // 4 + y // 4) % 2) == 0
    for ax, on in ((x, th), (y, ~th)):
        for c, wd, col in ((64, 26, (.170, .165, .072)), (320, 26, (.170, .165, .072)), (192, 5, (.50, .42, .27)), (448, 5, (.50, .42, .27))): k = (np.abs(ax - c) < wd) & on; base[k] = base[k] * .35 + np.array(col) * .75 * (1 + .24 * (r.random((k.sum(), 1)) - .5))
    save(Image.fromarray((np.clip(base, 0, 1) ** (1 / 1.35) * 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS), 'fabric_seat')
if __name__ == '__main__':
    for f in (H.gauges, plate, labels, cloth, H.sidewall): f()
