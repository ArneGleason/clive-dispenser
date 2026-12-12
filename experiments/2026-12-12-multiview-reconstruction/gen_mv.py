import sys, time, torch
sys.path.insert(0, '/home/user/tools/Hunyuan3D-2')
from PIL import Image
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline
torch.set_num_threads(4)
d = sys.argv[1]; out = sys.argv[2]; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 12345
steps = int(sys.argv[4]) if len(sys.argv) > 4 else 5
octree = int(sys.argv[5]) if len(sys.argv) > 5 else 256
sub = sys.argv[6] if len(sys.argv) > 6 else 'hunyuan3d-dit-v2-mv-turbo'
images = {k: Image.open(f'{d}/{k}.png').convert('RGBA') for k in ['front', 'left', 'back']}
t = time.time()
pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained('tencent/Hunyuan3D-2mv', subfolder=sub,
        variant='fp16', device='cpu', dtype=torch.float32)
print('loaded', time.time() - t, flush=True)
pipe.enable_flashvdm(mc_algo='mc')
t = time.time()
mesh = pipe(image=images, num_inference_steps=steps, octree_resolution=octree, num_chunks=20000,
            generator=torch.manual_seed(seed), output_type='trimesh')[0]
print('gen', time.time() - t, flush=True)
mesh.export(out)
print(mesh)
