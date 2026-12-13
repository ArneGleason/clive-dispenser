"""Export the fixed cage at Multires levels 0-3 (fitted detail) as raw quads for viewer.html.
usage: python export_levels.py IN.blend OUT_DIR   -> L{n}_pos.f32 (xyz, Y up), L{n}_quad.u32 (4 per face; a triangle repeats its last corner)"""
import sys, os, bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
cage = bpy.data.objects['B_quad_cage']; mr = [m for m in cage.modifiers if m.type == 'MULTIRES'][0]
for L in range(4):
    mr.levels = L; mr.sculpt_levels = max(L, 0); mr.render_levels = max(mr.render_levels, L)
    dg = bpy.context.evaluated_depsgraph_get(); ev = cage.evaluated_get(dg); me = ev.to_mesh()
    P = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
    P = (np.array(cage.matrix_world) @ np.c_[P, np.ones(len(P))].T).T[:, :3]
    P = np.c_[P[:, 0], P[:, 2], -P[:, 1]].astype(np.float32)          # Blender Z-up -> Y-up, front +Z
    Q = []
    for p in me.polygons:
        v = list(p.vertices); Q.append(v + [v[-1]] * (4 - len(v)) if len(v) <= 4 else v[:4])
    Q = np.array(Q, np.uint32)
    P.tofile(f'{out}/L{L}_pos.f32'); Q.tofile(f'{out}/L{L}_quad.u32')
    print(L, len(P), 'verts', len(Q), 'faces', sum(len(p.vertices) != 4 for p in me.polygons), 'non-quads')
    ev.to_mesh_clear()
