"""Clay render with the mesh's own edges drawn on it (quads stay quads), for retopology checks.
usage: python render_wire.py MESH OUT_DIR [samples] [--nowire] [--sharp FILE.sharp] [--head] [--thick K]
--sharp draws QuadWild's feature edges (MESH must be the matching *_rem.obj) as red tubes; --head adds a
3/4 close-up of the head; --thick scales the wire thickness (default 1); --focus x,y,z,nx,ny,nz [--focus-size 0.16] renders one
close-up of that spot instead (mesh coordinates, looking against the normal).
Views: front, side (his left, facing image-left like the sheet), back, 3/4 high, 3/4 low.
Assumes the mesh is Y-up with the front facing +Z (Hunyuan3D convention); it is converted to Blender Z-up."""
import sys, math, os, bpy, mathutils
mesh_path, out = sys.argv[1], sys.argv[2]
samples = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 64
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
ext = mesh_path.rsplit('.', 1)[-1].lower()
if ext in ('glb', 'gltf'): bpy.ops.import_scene.gltf(filepath=mesh_path)
elif ext == 'ply': bpy.ops.wm.ply_import(filepath=mesh_path)
elif ext == 'obj': bpy.ops.wm.obj_import(filepath=mesh_path, forward_axis='NEGATIVE_Z', up_axis='Y')
else: bpy.ops.wm.stl_import(filepath=mesh_path)
objs = [o for o in sc.objects if o.type == 'MESH']
obj = objs[0]
bpy.ops.object.select_all(action='DESELECT')
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = obj
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
# glTF import already converts Y-up to Z-up; front (+Z in glTF) becomes -Y in Blender.
bb = [obj.matrix_world @ mathutils.Vector(c) for c in obj.bound_box]
mn = mathutils.Vector([min(v[i] for v in bb) for i in range(3)])
mx = mathutils.Vector([max(v[i] for v in bb) for i in range(3)])
ctr = (mn + mx) / 2; h = mx.z - mn.z
shift = mathutils.Vector((ctr.x, ctr.y, mn.z)); obj.location -= shift
def arg(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
if arg('--sharp'):
    V = [tuple(map(float, l.split()[1:4])) for l in open(mesh_path) if l.startswith('v ')]
    Fc = [[int(t.split('/')[0]) - 1 for t in l.split()[1:4]] for l in open(mesh_path) if l.startswith('f ')]
    rows = [tuple(map(int, l.strip().split(','))) for l in open(arg('--sharp')).read().split()[1:]]
    eds = {tuple(sorted((Fc[f][e], Fc[f][(e + 1) % 3]))) for _, f, e in rows}
    used = sorted({i for e in eds for i in e}); idx = {v: k for k, v in enumerate(used)}
    lm = bpy.data.meshes.new('feat'); lm.from_pydata([(V[i][0], -V[i][2], V[i][1]) for i in used], [(idx[a], idx[b]) for a, b in eds], [])
    lo = bpy.data.objects.new('feat', lm); sc.collection.objects.link(lo); lo.location = -shift
    bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.context.view_layer.objects.active = lo
    bpy.ops.object.convert(target='CURVE'); lo.data.bevel_depth = h * 0.0035; lo.data.bevel_resolution = 2
    lmat = bpy.data.materials.new('feat'); lmat.use_nodes = True
    lmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.85, 0.05, 0.02, 1)
    lo.data.materials.append(lmat)
    bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True); bpy.context.view_layer.objects.active = obj
    print('feature edges', len(eds))
bpy.ops.object.shade_smooth()
mat = bpy.data.materials.new('clay'); mat.use_nodes = True
b = mat.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.55, 0.50, 0.45, 1); b.inputs['Roughness'].default_value = 0.55
obj.data.materials.clear(); obj.data.materials.append(mat)
if arg('--mark'):  # faces listed in a .npy (indices in file order) drawn in red
    import numpy as _np
    mk = bpy.data.materials.new('mark'); mk.use_nodes = True
    mk.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.9, 0.04, 0.02, 1)
    obj.data.materials.append(mk)
    for i in _np.load(arg('--mark')): obj.data.polygons[int(i)].material_index = 1
if '--nowire' not in sys.argv:
    bpy.ops.object.duplicate(); wire = bpy.context.active_object
    w_ = wire.modifiers.new('wire', 'WIREFRAME'); w_.thickness = h * 0.0016 * float(arg('--thick', 1)); w_.use_even_offset = False; w_.use_relative_offset = False
    w_.offset = 1
    wm = bpy.data.materials.new('wire'); wm.use_nodes = True
    wm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.03, 0.05, 0.12, 1)
    wire.data.materials.clear(); wire.data.materials.append(wm)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.57, 0.60, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.35
def light(name, loc, energy, size):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = energy; L.size = size
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o); o.location = loc
    d = mathutils.Vector((0, 0, h * 0.5)) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o
rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig)
for o in [light('key', (-1.2 * h, -1.6 * h, 1.6 * h), 220 * h * h, h), light('fill', (1.6 * h, -1.0 * h, 0.8 * h), 70 * h * h, h * 1.5),
          light('rim', (0.4 * h, 1.8 * h, 1.4 * h), 150 * h * h, h)]:
    o.parent = rig
cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = h * 1.08
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 700, 1000
sc.render.film_transparent = True; sc.view_settings.exposure = -0.8
sc.view_settings.view_transform = 'AgX'
views = {'front': (0, 0), 'side': (-90, 0), 'q34_high': (-35, 25)}
if '--head' in sys.argv: views['head'] = (-30, 12)
if arg('--focus'):   # x,y,z,nx,ny,nz in the mesh's own (Y-up) coordinates: one close-up looking at that spot
    fx, fy, fz, nx, ny, nz = map(float, arg('--focus').split(','))
    fp = mathutils.Vector((fx, -fz, fy)) - shift; fn = mathutils.Vector((nx, -nz, ny)).normalized()
    views = {'focus': None}
for name, ae in views.items():
    if name == 'focus':
        cam.ortho_scale = h * float(arg('--focus-size', 0.16)); co.location = fp + fn * 3 * h
        co.rotation_euler = (-fn).to_track_quat('-Z', 'Y').to_euler()
        rig.rotation_euler = (0, 0, math.atan2(fn.x, -fn.y))
        sc.render.filepath = f'{out}/{name}.png'; bpy.ops.render.render(write_still=True); continue
    az, el = ae
    cz = h * (0.56 if name == 'head' else 0.5); cam.ortho_scale = h * (0.44 if name == 'head' else 1.08)
    a, e = math.radians(az), math.radians(el); D = 3 * h
    co.location = (-D * math.sin(a) * math.cos(e), -D * math.cos(a) * math.cos(e), cz + D * math.sin(e))
    d = mathutils.Vector((0, 0, cz)) - co.location; co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    rig.rotation_euler = (0, 0, -a)
    sc.render.filepath = f'{out}/{name}.png'; bpy.ops.render.render(write_still=True)
print('rendered', out)
