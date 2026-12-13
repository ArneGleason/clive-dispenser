#!/bin/zsh
# Hunyuan3D-2.1 single-image runs, 50 steps, octree 512
cd "$(dirname $0)/.."
export PYTORCH_ENABLE_MPS_FALLBACK=1 HY21=~/code/github.com/arnegleason/_tools/Hunyuan3D-2.1/hy3dshape
P=~/code/github.com/arnegleason/_tools/Hunyuan3D-2/.venv/bin/python
for job in "front 12345" "front 7" "left 12345" "left 7"; do
  set -- ${=job}
  $P gen_21.py inputs/$1.png sharper/h21_$1_s$2_o512.glb $2 50 512 > sharper/h21_$1_s$2_o512.log 2>&1
done
