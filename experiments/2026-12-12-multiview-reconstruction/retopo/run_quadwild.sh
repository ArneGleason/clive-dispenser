#!/bin/zsh
# Rebuild the crease-guided QuadWild cage of body B from raw/full_s7_o384.glb, end to end.
# Needs: QuadWild-BiMDF built (see README.md), a Python with numpy, scipy, trimesh, fast_simplification
# (PY), and Blender's bpy (BPY) for the Multires fit. Steps 1-7 take a few minutes; step 8 a few more.
set -e
HERE=${0:A:h}; EXP=$HERE/..
QW=${QW:-$HOME/code/github.com/arnegleason/_tools/quadwild-bimdf}
PY=${PY:-$HOME/code/github.com/arnegleason/_tools/Hunyuan3D-2/.venv/bin/python}
BPY=${BPY:-$HOME/code/github.com/arnegleason/_tools/bpyenv/.venv/bin/python}
W=$HERE/work; mkdir -p $W/creases; ORIG=$W/B_original.glb
# 1. body B: largest piece of the seed-7 three-view mesh; a 100k-triangle copy for QuadWild
$PY - "$EXP/raw/full_s7_o384.glb" "$ORIG" "$W/B.obj" <<'PYEOF'
import sys, numpy as np, trimesh, fast_simplification as fs
m = trimesh.load(sys.argv[1], force='mesh'); m = max(m.split(only_watertight=False), key=lambda c: len(c.faces))
m.export(sys.argv[2])
v, f = fs.simplify(m.vertices.astype(np.float32), m.faces, target_count=100000)
d = trimesh.Trimesh(v, f); d.remove_unreferenced_vertices(); d.export(sys.argv[3])
PYEOF
# 2. QuadWild's own isotropic remesh (no crease detection)
(cd $W && $QW/build/Build/bin/quadwild B.obj 1 $HERE/quadwild_config/remesh_setup.txt > remesh.log)
# 3. rebuild continuous crease lines from curvature, bridge gaps, straighten them
$PY $HERE/rebuild_creases.py $W/B_rem.obj $W/creases/C.sharp --high 60 --low 25 --relax-out $W/creases/C.obj --relax 8
# 4-5. QuadWild: field + patch tracing along those lines, then Bi-MDF quantization and quad extraction
(cd $W/creases && $QW/build/Build/bin/quadwild C.obj 2 $HERE/quadwild_config/prep_setup.txt C.sharp > trace.log)
(cd $QW && build/Build/bin/quad_from_patches $W/creases/C_rem_p0.obj 1 $HERE/quadwild_config/flow_s1.9.txt > $W/creases/quads.log)
# 6. patch the two tiny holes QuadWild leaves between the legs
$PY $HERE/fill_quad_holes.py $W/creases/C_rem_p0_1_quadrangulation_smooth.obj $W/B_quadwild_creases.obj
# 7. untangle every flipped / folded face locally, keeping crease vertices on their lines
$PY $HERE/fix_flips.py $ORIG $W/B_quadwild_creases.obj $W/B_quadwild_creases_fixed.obj --creases $W/creases/C.obj $W/creases/C.sharp
$PY $HERE/cage_check.py $ORIG $W/B_quadwild_creases_fixed.obj
# 8. Multires fit onto the original, then a compact .blend
$BPY $HERE/multires.py $ORIG $W/B_quadwild_creases_fixed.obj $W/B_quadwild_creases_fixed 4 > $W/multires.log
$BPY $HERE/compact_blend.py $W/B_quadwild_creases_fixed.blend $W/B_quadwild_creases_fixed_compact.blend
$PY $HERE/distance.py $ORIG $W/B_quadwild_creases_fixed.obj $W/B_quadwild_creases_fixed_multires.obj
