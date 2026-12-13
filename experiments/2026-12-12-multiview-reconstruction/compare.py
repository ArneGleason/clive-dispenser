"""Stack the sheet's three views above matching renders (same height), with labels.
usage: python compare.py INPUT_DIR RENDER_DIR OUT.jpg [label]"""
import sys
from PIL import Image, ImageDraw, ImageFont
inp, rd, out = sys.argv[1:4]; label = sys.argv[4] if len(sys.argv) > 4 else 'reconstruction'
H = 700
def fit(im, bg):
    im = im.convert('RGBA'); bb = im.getbbox() if im.mode == 'RGBA' and im.getchannel('A').getextrema()[0] < 255 else None
    if bb is None:  # opaque render: crop to non-background
        import numpy as np
        a = np.asarray(im.convert('RGB')).astype(int); b0 = a[2, 2]
        m = (abs(a - b0).max(-1) > 12); ys, xs = m.nonzero(); bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    im = im.crop(bb); s = (H - 40) / im.height; im = im.resize((int(im.width * s), H - 40), Image.LANCZOS)
    c = Image.new('RGB', (520, H), bg); c.paste(im, ((520 - im.width) // 2, 20), im); return c
top = [fit(Image.open(f'{inp}/{k}.png'), (225, 225, 228)) for k in ['front', 'left', 'back']]
bot = [fit(Image.open(f'{rd}/{k}.png'), (140, 143, 150)) for k in ['front', 'side', 'back']]
W = 520 * 3; c = Image.new('RGB', (W, 2 * H + 80), (30, 30, 34)); d = ImageDraw.Draw(c)
try: f = ImageFont.truetype('DejaVuSans-Bold.ttf', 26)
except Exception: f = ImageFont.load_default()
d.text((16, 8), 'Approved sheet (front, side, back)', fill='white', font=f)
for i, im in enumerate(top): c.paste(im, (520 * i, 40))
d.text((16, H + 48), label, fill='white', font=f)
for i, im in enumerate(bot): c.paste(im, (520 * i, H + 80))
c.save(out, quality=90)
