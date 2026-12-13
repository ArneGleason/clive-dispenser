"""Shrink a multires.py .blend for the repo: drop the subdivision-only comparison copy and save compressed.
usage: python compact_blend.py IN.blend OUT.blend"""
import sys, bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
for o in list(bpy.data.objects):
    if o.name.startswith('B_subdiv_only'): bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.outliner.orphans_purge(do_recursive=True) if bpy.context.area else None
for m in list(bpy.data.meshes):
    if m.users == 0: bpy.data.meshes.remove(m)
print([(o.name, o.type, o.hide_get() if hasattr(o, 'hide_get') else None, [md.type for md in o.modifiers]) for o in bpy.data.objects])
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2], compress=True)
