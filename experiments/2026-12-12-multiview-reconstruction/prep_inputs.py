"""Cut the front, side (his left, facing image-left) and back views out of the
approved turnaround and give them alpha masks for multi-view image-to-3D.
Needs: pip install rembg onnxruntime pillow scipy numpy"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
from rembg import remove, new_session
sheet, out = sys.argv[1], sys.argv[2]
im = Image.open(sheet).convert('RGB')
boxes = {'front': (40, 95, 460, 935), 'left': (450, 95, 980, 935), 'back': (1060, 95, 1500, 935)}
s = new_session('isnet-general-use')
for k, b in boxes.items():
    crop = im.crop(b); rgb = np.asarray(crop).astype(float)
    a = np.asarray(remove(crop, session=s))[..., 3].astype(float)
    bg = np.median(np.concatenate([rgb[:20].reshape(-1, 3), rgb[:, :10].reshape(-1, 3)]), 0)
    m = ndimage.binary_fill_holes(ndimage.binary_opening(np.abs(rgb - bg).max(-1) > 14, iterations=2))
    lab, n = ndimage.label(m); m = lab == (np.argmax(ndimage.sum(m, lab, range(1, n + 1))) + 1)
    zone = np.zeros_like(m); zone[int(rgb.shape[0] * 0.85):] = True   # rembg drops part of the plinth
    a = np.where(zone, np.maximum(a, m * 255), a)
    Image.fromarray(np.dstack([rgb.astype(np.uint8), a.astype(np.uint8)])).save(f'{out}/{k}.png')
