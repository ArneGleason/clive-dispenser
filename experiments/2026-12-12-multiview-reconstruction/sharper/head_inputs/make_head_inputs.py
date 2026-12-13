"""Head-and-beard crops (cap tip to beard tip) of the sheet views for head-only image-to-3D.
Crops come from inputs/*.png (already cut from the sheet at its native resolution), upscaled 2x
with Lanczos (alpha too), padded to a square with transparent margin.
usage: python sharper/head_inputs/make_head_inputs.py   (from the experiment folder)"""
import numpy as np
from PIL import Image
BOXES = {'front': (30, 0, 390, 520), 'left': (0, 0, 380, 520), 'back': (30, 0, 410, 520)}   # px in inputs/*.png
for k, b in BOXES.items():
    im = Image.open(f'inputs/{k}.png').convert('RGBA').crop(b)
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    a = np.array(im); a[..., 3] = np.where(a[..., 3] < 8, 0, a[..., 3]); im = Image.fromarray(a)
    S = int(max(im.size) * 1.08)
    sq = Image.new('RGBA', (S, S), (0, 0, 0, 0)); sq.paste(im, ((S - im.width) // 2, (S - im.height) // 2))
    sq.save(f'sharper/head_inputs/{k}.png'); print(k, b, '->', sq.size)
