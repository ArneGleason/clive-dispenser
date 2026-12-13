"""Reference head crops above the head close-ups. usage: python head_sheet.py RENDER_DIR OUT.jpg"""
import sys
from PIL import Image
rd, out = sys.argv[1:3]
S = 600
def ref(name, box):
    im = Image.open(f'inputs/{name}.png').convert('RGBA'); bg = Image.new('RGBA', im.size, (225, 225, 228, 255))
    bg.alpha_composite(im); return bg.convert('RGB').crop(box).resize((S, S), Image.LANCZOS)
top = [ref('front', (60, 200, 360, 500)), ref('left', (0, 200, 300, 500))]
bot = []
for k in ['head_front', 'head_side', 'head_q34']:
    im = Image.open(f'{rd}/{k}.png').convert('RGBA'); bg = Image.new('RGBA', im.size, (140, 143, 150, 255))
    bg.alpha_composite(im); bot.append(bg.convert('RGB').resize((S, S), Image.LANCZOS))
c = Image.new('RGB', (S * 3, S * 2), (30, 30, 34))
for i, im in enumerate(top): c.paste(im, (S * i, 0))
for i, im in enumerate(bot): c.paste(im, (S * i, S))
c.save(out, quality=90)
