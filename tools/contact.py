"""Contact sheet for the Blender previews: python tools/contact.py DIR out.png cols"""
import sys, glob, os
from PIL import Image
d, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3])
ims = [Image.open(f).convert('RGB') for f in sorted(glob.glob(os.path.join(d, '*.png')))]
w, h = ims[0].size; rows = -(-len(ims) // cols)
sheet = Image.new('RGB', (w * cols, h * rows))
for i, im in enumerate(ims): sheet.paste(im, (w * (i % cols), h * (i // cols)))
sheet.save(out)
