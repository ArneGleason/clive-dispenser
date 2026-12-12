"""Local checks for turn 11. Run in Blender on the saved candidate."""

import bpy
import bmesh
from mathutils.bvhtree import BVHTree

graph = bpy.context.evaluated_depsgraph_get()
parts = {
    o.name: o
    for o in bpy.context.scene.objects
    if o.type == "MESH" and not o.hide_render and "source" not in o.name
}
trees = {}


def tree(prefix):
    (name,) = [n for n in parts if n.startswith(prefix)]
    if name not in trees:
        obj = parts[name]
        mesh = bmesh.new()
        mesh.from_object(obj, graph)
        mesh.transform(obj.matrix_world)
        mesh.faces.ensure_lookup_table()
        trees[name] = bvh = BVHTree.FromBMesh(mesh)
        if name.startswith(("Cap |", "Sleeve |", "Boot |")):
            bad = sum(not e.is_manifold for e in mesh.edges)
            pairs = [
                (i, j)
                for i, j in bvh.overlap(bvh)
                if i < j and not set(mesh.faces[i].verts).intersection(mesh.faces[j].verts)
            ]
            print(name, "nonmanifold edges", bad, "nonadjacent overlap pairs", len(pairs))
            assert not bad and not pairs and mesh.calc_volume(signed=True) > 0
        mesh.free()
    return trees[name]


def touches(a, b):
    # Existence of crossing polygons, not proof of a sound final union.
    count = len(tree(a).overlap(tree(b)))
    print(a, b, count, "crossings")
    assert count > 0


touches("Cap |", "Bust |")
touches("Cap |", "Hair |")
for sign, side in [(-1, "right"), (1, "left")]:
    boot = "Boot | domed toe and folded vamp " + str(sign)
    sleeve = "Sleeve | " + side
    hand = "Hand | " + side
    touches(boot, "Plinth |")
    touches(boot, "Trousers |")
    touches(sleeve, "Smock | fitted")
    touches(sleeve, hand)
    touches(hand, "Trousers |")
print("Checks complete")
