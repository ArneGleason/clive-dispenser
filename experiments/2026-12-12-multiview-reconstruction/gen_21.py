"""Single-image shape generation with Hunyuan3D-2.1 (shape stage only, no paint).
usage: python gen_21.py IMAGE.png OUT.glb [seed] [steps] [octree] [device] [guidance]
Needs the Tencent-Hunyuan/Hunyuan3D-2.1 repo (HY21 env var points at its hy3dshape folder).
Runs on MPS with PYTORCH_ENABLE_MPS_FALLBACK=1 in the Hunyuan3D-2 venv."""
import os, sys, time, torch
sys.path.insert(0, os.environ.get('HY21', os.path.expanduser('~/tools/Hunyuan3D-2.1/hy3dshape')))
from PIL import Image
from hy3dshape.pipelines import Hunyuan3DDiTFlowMatchingPipeline
a = sys.argv
img, out = a[1], a[2]
seed = int(a[3]) if len(a) > 3 else 12345
steps = int(a[4]) if len(a) > 4 else 50
octree = int(a[5]) if len(a) > 5 else 512
device = a[6] if len(a) > 6 else ('mps' if torch.backends.mps.is_available() else 'cpu')
guidance = float(a[7]) if len(a) > 7 else 5.0
image = Image.open(img).convert('RGBA')
t = time.time()
pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained('tencent/Hunyuan3D-2.1', device=device,
                                                        dtype=torch.float32)
pipe.to(device, torch.float32)
print('loaded', round(time.time() - t), 's on', device, flush=True)
t = time.time()
mesh = pipe(image=image, num_inference_steps=steps, octree_resolution=octree, num_chunks=20000,
            guidance_scale=guidance, generator=torch.manual_seed(seed), output_type='trimesh')[0]
print('generated', round(time.time() - t), 's', flush=True)
mesh.export(out)
print(out, len(mesh.vertices), 'verts', len(mesh.faces), 'faces')
