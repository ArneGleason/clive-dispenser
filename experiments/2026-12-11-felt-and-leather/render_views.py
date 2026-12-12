"""Blender arguments after -- are output directory, samples, resolution, then views. Use clay in the directory name for the neutral material."""

import bpy, sys, math
from mathutils import Vector
from pathlib import Path

arg = sys.argv[sys.argv.index("--") + 1 :]
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(arg[1])
sc.cycles.use_denoising = True
sc.render.image_settings.file_format = "PNG"
cam = sc.camera
rig = [bpy.data.objects[n] for n in ("Key softbox", "Fill light", "Rim light")]
base = [o.location.copy() for o in rig]
if "clay" in Path(arg[0]).name:
    mat = bpy.data.materials.new("Clay")
    mat.use_nodes = True
    bs = mat.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.58, 0.52, 0.44, 1)
    bs.inputs["Roughness"].default_value = 0.67
    for ob in sc.objects:
        if ob.type == "MESH":
            for slot in ob.material_slots:
                slot.material = mat
views = {
    "front": (0, 0),
    "hero": (-17, 6),
    "side": (90, 0),
    "rear": (180, 0),
    "high": (135, 29),
    "low": (53, -13),
    "opposite": (-64, 16),
    "top": (-25, 60),
    "wink": (38, 9),
    "cap": (0, 4),
    "hook": (105, 14),
    "backcap": (182, 11),
    "face": (-7, 2),
    "shoes": (-27, 7),
    "arm": (63, 7),
}
for name in arg[3:]:
    a, e = map(math.radians, views[name])
    center, scale = (0, -3, 56), 124
    if name in ("cap", "hook", "backcap"):
        center, scale = (0, -15, 91), 51
    if name == "face":
        center, scale = (0, -27, 69), 49
    if name == "shoes":
        center, scale = (0, -1, 20), 53
    if name == "arm":
        center, scale = (13, -7, 49), 48
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.data.ortho_scale = scale
    cam.location = Vector(center) + d * 300
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    for light, loc in zip(rig, base):
        light.location = (
            loc.x * math.cos(a) - loc.y * math.sin(a),
            loc.x * math.sin(a) + loc.y * math.cos(a),
            loc.z,
        )
        light.rotation_euler = (
            (Vector((0, -5, 55)) - light.location).to_track_quat("-Z", "Y").to_euler()
        )
    sc.render.resolution_x = sc.render.resolution_y = int(arg[2])
    sc.render.resolution_percentage = 100
    sc.render.filepath = str(Path(arg[0]).resolve() / (name + ".png"))
    bpy.ops.render.render(write_still=True)
