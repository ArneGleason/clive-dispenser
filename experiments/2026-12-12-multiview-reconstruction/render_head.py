"""Head and beard close-ups in the same clay setup as render_views.py.
usage: python render_head.py MESH OUT_DIR [samples]
Writes head_front.png, head_side.png, head_q34.png.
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
elif ext == 'obj': bpy.ops.wm.obj_import(filepath=mesh_path)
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
obj.location -= mathutils.Vector((ctr.x, ctr.y, mn.z))
bpy.ops.object.shade_smooth()
mat = bpy.data.materials.new('clay'); mat.use_nodes = True
b = mat.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.55, 0.50, 0.45, 1); b.inputs['Roughness'].default_value = 0.55
obj.data.materials.clear(); obj.data.materials.append(mat)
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
cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = h * 0.40
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 900, 900
sc.render.film_transparent = True; sc.view_settings.exposure = -0.8
sc.view_settings.view_transform = 'AgX'
views = {'head_front': (0, 0), 'head_side': (-90, 0), 'head_q34': (-35, 8), 'head_back': (180, 8)}
TZ = h * 0.60  # beard/face height above the base
TY = -0.30 * h / 2  # head sits forward of the body axis
for name, (az, el) in views.items():
    a, e = math.radians(az), math.radians(el); D = 3 * h
    co.location = (-D * math.sin(a) * math.cos(e), TY - D * math.cos(a) * math.cos(e), TZ + D * math.sin(e))
    d = mathutils.Vector((0, TY, TZ)) - co.location; co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    rig.rotation_euler = (0, 0, -a)
    sc.render.filepath = f'{out}/{name}.png'; bpy.ops.render.render(write_still=True)
print('rendered', out)
