"""Multi-view image-to-3D for Clive with Hunyuan3D-2mv.
usage: python gen_mv.py INPUT_DIR OUT.glb [seed] [steps] [octree] [subfolder] [device] [guidance]
INPUT_DIR holds front.png, left.png, back.png (RGBA). Needs the Tencent/Hunyuan3D-2 repo on
PYTHONPATH (HY3D env var), transformers<4.50, diffusers<0.33."""
import os, sys, time, torch
sys.path.insert(0, os.environ.get('HY3D', os.path.expanduser('~/tools/Hunyuan3D-2')))
from PIL import Image
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline
a = sys.argv
d, out = a[1], a[2]
seed = int(a[3]) if len(a) > 3 else 12345
steps = int(a[4]) if len(a) > 4 else 5
octree = int(a[5]) if len(a) > 5 else 256
sub = a[6] if len(a) > 6 else 'hunyuan3d-dit-v2-mv-turbo'
device = a[7] if len(a) > 7 else ('mps' if torch.backends.mps.is_available() else 'cpu')
guidance = float(a[8]) if len(a) > 8 else 5.0
images = {k: Image.open(f'{d}/{k}.png').convert('RGBA') for k in ['front', 'left', 'back']}
t = time.time()
pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained('tencent/Hunyuan3D-2mv', subfolder=sub,
        variant='fp16', device=device, dtype=torch.float32)
if 'turbo' in sub or 'fast' in sub:
    pipe.enable_flashvdm(mc_algo='mc')   # swaps in an fp16 turbo VAE, so cast after this
pipe.to(device, torch.float32)
print('loaded', round(time.time() - t), 's on', device, flush=True)
t = time.time()
mesh = pipe(image=images, num_inference_steps=steps, octree_resolution=octree, num_chunks=20000,
            guidance_scale=guidance, generator=torch.manual_seed(seed), output_type='trimesh')[0]
print('generated', round(time.time() - t), 's', flush=True)
mesh.export(out)
print(out, len(mesh.vertices), 'verts', len(mesh.faces), 'faces')
