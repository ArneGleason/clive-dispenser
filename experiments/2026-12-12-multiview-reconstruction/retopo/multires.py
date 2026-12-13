"""Detail back onto a quad cage: Multires (Catmull-Clark) subdivided LEVELS times, reshaped onto the
original mesh (a subdivided copy shrinkwrapped to the original's nearest surface, then Multires
Reshape). Also a plain subdivision-only copy for comparison. Saves a .blend (cage with Multires live,
original hidden) and OBJs of the results.
usage: python multires.py ORIGINAL.glb CAGE.obj OUT_PREFIX [LEVELS]"""
import sys, time, bpy
orig_p, cage_p, pre = sys.argv[1:4]; L = int(sys.argv[4]) if len(sys.argv) > 4 else 4
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=orig_p)
orig = [x for x in bpy.context.scene.objects if x.type == 'MESH'][0]; orig.name = 'B_original'
bpy.ops.wm.obj_import(filepath=cage_p, forward_axis='NEGATIVE_Z', up_axis='Y')
cage = [x for x in bpy.context.scene.objects if x.type == 'MESH' and x != orig][0]; cage.name = 'B_quad_cage'
def only(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
# plain subdivision (no fitting), for comparison
only(cage); bpy.ops.object.duplicate(); sub = bpy.context.active_object; sub.name = 'B_subdiv_only'
m = sub.modifiers.new('sub', 'SUBSURF'); m.levels = m.render_levels = L; bpy.ops.object.modifier_apply(modifier='sub')
# target: subdivided copy wrapped onto the original
only(cage); bpy.ops.object.duplicate(); tgt = bpy.context.active_object
m = tgt.modifiers.new('sub', 'SUBSURF'); m.levels = m.render_levels = L; bpy.ops.object.modifier_apply(modifier='sub')
s = tgt.modifiers.new('wrap', 'SHRINKWRAP'); s.target = orig; s.wrap_method = 'NEAREST_SURFACEPOINT'
bpy.ops.object.modifier_apply(modifier='wrap')
# the cage keeps a live Multires at level L, reshaped to the target
only(cage); mr = cage.modifiers.new('Multires', 'MULTIRES')
for _ in range(L): bpy.ops.object.multires_subdivide(modifier='Multires', mode='CATMULL_CLARK')
bpy.ops.object.select_all(action='DESELECT'); tgt.select_set(True); cage.select_set(True); bpy.context.view_layer.objects.active = cage
bpy.ops.object.multires_reshape(modifier='Multires')
bpy.data.objects.remove(tgt)
print(f'multires level {L} reshaped {time.time() - t0:.0f} s')
for o, name in [(cage, 'multires'), (sub, 'subdiv_only')]:
    only(o); bpy.ops.wm.obj_export(filepath=f'{pre}_{name}.obj', export_selected_objects=True, apply_modifiers=True,
                                   export_materials=False, export_uv=False, export_normals=False,
                                   forward_axis='NEGATIVE_Z', up_axis='Y')
orig.hide_set(True); orig.hide_render = True; sub.hide_set(True); sub.hide_render = True
mr.levels = 2; mr.sculpt_levels = L; mr.render_levels = L                   # light in the viewport, full in renders
bpy.ops.wm.save_as_mainfile(filepath=f'{pre}.blend')
print('saved', f'{pre}.blend', f'{time.time() - t0:.0f} s')
