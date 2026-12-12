"""Turn 11. Run in Blender 5.2 on the turn 10 scene, in background mode."""

from pathlib import Path
from math import sin, cos, exp, pi, radians, tanh
import bpy
import bmesh

from mathutils import Vector, Quaternion

out = Path(__file__).resolve().parent
scene = bpy.context.scene
scene.render.resolution_percentage = 100
bpy.context.preferences.filepaths.save_version = 0


def smooth(u):
    t = min(1.0, max(0.0, u))
    return t * t * (3 - 2 * t)


def bell(x, width):
    return exp(-((x / width) ** 2))


def loft(source, name, rows, levels=2):
    """Closed cage with quads around the profile and an inset closure at either end."""
    count = len(rows[0])
    faces = []
    for j in range(len(rows) - 1):
        for i in range(count):
            a = j * count + i
            b = j * count + (i + 1) % count
            faces.append((a, b, b + count, a + count))
    faces.extend(
        [tuple(reversed(range(count))), tuple(range((len(rows) - 1) * count, len(rows) * count))]
    )
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([v for row in rows for v in row], [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    for poly in mesh.polygons:
        poly.use_smooth = True
    dest = bpy.data.objects.new(name, mesh)
    source.users_collection[0].objects.link(dest)
    for mat in source.data.materials:
        mesh.materials.append(mat)
    mod = dest.modifiers.new("Round the drawn sections", "SUBSURF")
    mod.levels = mod.render_levels = levels
    bpy.data.objects.remove(source, do_unlink=True)
    return dest


def cap(source):
    # Keep the fitted inner lip. A little extra rise clears the brow in front.
    rows = []
    for j in range(10):
        ring = []
        for i in range(80):
            t = 2 * pi * i / 80
            x, y, z = source.data.vertices[80 * j + i].co
            rise = 1.08 * max(0, cos(t - 0.04)) ** 5 - 0.5 * sin(t) ** 4
            spread = 0.55 * smooth(j / 8)
            ring.append(Vector((x + spread * sin(t), y - spread * cos(t), z + rise * smooth(j / 7))))
        rows.append(ring)

    # In the unrolled fabric chart each welt has two tapered ends. One shoulder
    # catches a fold as a different one dies out. The crease sits above its roll.
    paths = [
        (-110, -7, 106, 7.55, 5.6, 2.65, 2.5),
        (-24, 77, 170, 11.55, -6.0, 2.65, 2.3),
        (70, 169, 287, 10.0, 8.3, 2.55, 2.6),
        (165, 322, 412, 15.4, -5.9, 2.12, 2.0),
        (34, 117, 207, 17.3, 4.3, 1.25, 1.85),
    ]
    for j in range(1, 45):
        u = j / 44
        h = u * 21
        ring = []
        for i, lip in enumerate(rows[9]):
            t = 2 * pi * i / 80
            # The crown rises out of a bell-shaped shell and leans to the nape.
            z = lip.z + (99.9 - lip.z) * u
            a = 18.5 - 11.45 * u - 1.05 * sin(pi * u)
            d = 19.3 - 11.9 * u - 1.2 * sin(pi * u)
            cx = -1.9 * sin(pi * u) - 0.35 * u
            cy = -15.6 + 5.3 * smooth(u)
            r = -1.48 * bell(h - 2.9, 1.38)
            sag = 0.0
            for start, peak, end, height, slope, lift, breadth in paths:
                deg = (i * 4.5 - start) % 360 + start
                if deg >= end:
                    continue
                k = (deg - peak) / (peak - start if deg < peak else end - peak)
                relief = lift * cos(pi * k / 2) ** 2
                offset = h - height - slope * k - 1.3 * sin(pi * k)
                r += 1.23 * relief * (bell(offset, breadth) - 0.63 * bell(offset - 2.05, 0.95))
                sag -= 0.44 * relief * bell(offset + 0.46, 1.96)
            r *= smooth(h / 2) * smooth((21 - h) / 4)
            p = Vector(
                (
                    cx + (a + r) * sin(t),
                    cy - (d + r) * cos(t),
                    z + sag * smooth((21 - h) / 4) * smooth(h / 3),
                )
            )
            base = Vector((18.5 * sin(t), -15.6 - 19.3 * cos(t), lip.z))
            p += (lip - base) * (1 - smooth(h / 6))
            ring.append(p)
        rows.append(ring)
    # Transport a shrinking circular section around the bend. The slight
    # forward component keeps the tip visible from the side and behind.
    c = Vector((-0.35, -10.3, 99.9))
    axis = Vector((0.49, 0.872, 0)).normalized()
    span = 25.0

    def angle(t):
        return radians(183 * (0.52 * t + 0.48 * smooth(t)))

    for j in range(1, 41):
        u = j / 40
        c += Quaternion(axis, angle(u - 0.0125)) @ Vector((0, 0, span / 40))
        rotation = Quaternion(axis, angle(u))
        radius = 7.05 - 4.38 * u - 0.62 * sin(pi * u)
        if u > 0.875:
            radius *= max(0.018, 1 - ((u - 0.875) / 0.125) ** 2) ** 0.5
        rows.append(
            [
                c + rotation @ Vector((radius * sin(i * pi / 40), -radius * 1.05 * cos(i * pi / 40), 0))
                for i in range(80)
            ]
        )
    return loft(source, "Cap | swept felt with folded return", rows, 1)


def sleeve(source, sign):
    # A continuous cross section rolls back twice at the lifted cuff.
    profile = [
        (17.6, -9.5, 44.8, 4.4, 5.2),
        (17.7, -9.6, 44.4, 5.6, 6.3),
        (17.9, -9.6, 44.5, 6.8, 7.6),
        (18, -9.5, 45.3, 7.5, 8.35),
        (18, -9.5, 46.6, 7.6, 8.55),
        (18, -9.5, 47.4, 7.1, 8.0),
        (18, -9.4, 47.75, 6.35, 7.2),
        (18.1, -9.3, 48.05, 7.35, 8.35),
        (18.2, -9.2, 48.9, 7.87, 8.75),
        (18.3, -9.1, 50.0, 7.6, 8.6),
        (18.4, -8.8, 50.5, 6.95, 7.9),
        (18.4, -8.6, 50.6, 5.85, 6.9),
        (18.6, -8.2, 51.8, 6.65, 7.5),
        (18.9, -7.7, 53.5, 6.6, 8.2),
        (18.9, -7.1, 55.7, 6.4, 8.3),
        (18.7, -6.3, 58.2, 6.45, 8.65),
        (18.1, -5.9, 60.6, 6.5, 8.55),
        (17.2, -5.6, 63.3, 6.45, 8.3),
        (15.7, -5, 65.6, 6.25, 7.9),
        (13.7, -4.1, 67.6, 5.8, 6.8),
        (11.5, -3, 68.9, 4.9, 5.5),
        (9, -2.5, 69.3, 3.3, 3.8),
        (8, -2, 68.9, 1, 1),
    ]
    rows = []
    for x, y, z, a, d in profile:
        ring = []
        for i in range(40):
            t = i * pi / 20
            u = z - 54 + 3.4 * sin(t + 0.52) + 0.65 * sign
            r = 1.76 * bell(u, 2.15) - 1.38 * bell(u - 2.65, 1.26) + 1.34 * bell(u - 5.1, 1.8)
            r *= smooth((z - 50) / 3) * (0.72 + 0.28 * cos(2 * t))
            r -= 0.87 * bell(t - 5.65 - 0.08 * (z - 59), 0.27) * bell(z - 59, 5.1)
            lift = (-1.85 * sin(t) + 1.6 * cos(t) + 0.48 * sin(2 * t + sign)) * (
                1 - smooth((z - 51) / 12)
            )
            ring.append((sign * (x + (a + r) * sin(t)), y - (d + r) * cos(t), z + lift))
        rows.append(ring)
    return loft(source, source.name.split(" draped")[0] + " | gathered double turnback", rows)


def boots(source, sign):
    # Cross-sections through the upper, from the flat outsole to the shaft.
    # The toe stays broad while its front edge recedes rapidly over the vamp.
    sections = [
        (10.41, -17.9, 15.1, 8.62),
        (10.51, -18.7, 15.6, 8.98),
        (11.38, -18.9, 15.7, 9.06),
        (11.96, -18.7, 15.6, 9.0),
        (12.22, -18.2, 15.1, 8.7),
        (12.33, -17.55, 14.8, 8.28),
        (12.64, -17.78, 14.8, 8.6),
        (13.32, -18.28, 14.95, 8.97),
        (14.6, -18.17, 14.8, 9.0),
        (16.2, -17.48, 14.6, 8.8),
        (17.43, -16.18, 14.4, 8.46),
        (18.65, -14.28, 14.1, 8.07),
        (19.38, -11.95, 13.95, 7.65),
        (19.7, -9.6, 13.9, 7.34),
        (19.78, -8.35, 13.9, 7.18),
        (20.08, -7.53, 13.94, 7.0),
        (20.6, -7.66, 14.2, 7.68),
        (21.2, -8.4, 14.3, 7.98),
        (22.04, -8.07, 14.2, 7.91),
        (22.6, -7.12, 14, 7.3),
        (23.12, -6.36, 13.8, 7.15),
        (24.2, -5.9, 13.85, 7.38),
        (25.8, -5.36, 13.67, 7.1),
        (26.6, -4.3, 12.4, 6.45),
    ]
    rows = []
    for z, front, back, width in sections:
        ring = []
        for i in range(56):
            t = i * pi / 28
            side, forward = sin(t), cos(t)
            y = (front + back - (back - front) * forward) / 2
            arch = 1.92 * bell(y - 2.3, 3.45) * smooth((14 - z) / 3.5)
            # Make a fuller toe last and inset the waist just before the heel block.
            w = width * (1 + 0.17 * forward**2 - 0.13 * bell(y - 1.5, 3.6) * smooth((20 - z) / 6))
            x = 9.69 - 0.061 * y + w * side
            lift = smooth((z - 12.5) / 6) * smooth((26.5 - z) / 4)
            crease = (0.86 * side + 0.29 * sign + 0.28 * sin(3 * t)) * lift
            ridge = 0.55 * bell(y + 8.4 + 1.9 * side**2, 1.1) * smooth((z - 13) / 5)
            ring.append((sign * x, y, z + arch + crease + ridge - 0.30 * smooth((15 - z) / 3)))
        rows.append(ring)
    boot = loft(source, "Boot | domed toe and folded vamp " + str(sign), rows)
    for p in boot.data.polygons:
        if p.index < 56 * 5 or p.index == len(boot.data.polygons) - 2:
            p.material_index = 1


def expression(source):
    # Lift the grin on the wink side and let its other end disappear under
    # the moustache. All of the neighbouring groups follow one smooth warp.
    for v in source.data.vertices:
        x, y, z = v.co
        front = smooth((-y - 20) / 10)
        lift = 2.15 * tanh(x / 7) * bell(z - 67, 7.9) * front
        smile = bell(x - 2, 8) * bell(z - 65, 4.5) * front
        y -= 1.65 * smile
        # Lift the free edge of the moustache to expose the crooked dental arch.
        z += 1.22 * smooth((-y - 33.1) / 2.8) * bell(z - 66.2, 2.6) * bell(x - 2, 9)
        z += 1.15 * front * bell(z - 84.7, 2.15) * bell(x, 8)
        y -= 1.96 * front * bell(z - 83.7, 2.06) * bell(x, 5.2)
        x -= 0.63 * bell(x + 6.2, 2.75) * bell(z - 76, 2.15) * front
        z += lift + 0.35 * smile
        brow = bell(abs(x) - 6, 4.3) * bell(z - 80, 2.35) * front
        z += 1.52 * brow
        y -= 0.65 * brow
        # An outward wave opposite the crown breaks the central beard point.
        x -= 2.55 * bell(z - 46, 5.5) * front
        v.co = (x, y, z)


for obj in list(scene.objects):
    sign = -1 if "right" in obj.name else 1
    if obj.name.startswith("Cap |"):
        crown = cap(obj)
    elif obj.name.startswith("Cuff |"):
        bpy.data.objects.remove(obj, do_unlink=True)
    elif obj.name.startswith("Sleeve |"):
        sleeve(obj, sign)
    elif obj.name.startswith("Boot |"):
        boots(obj, sign)
    elif obj.name.startswith("Hand |"):
        for v in obj.data.vertices:
            x, y, z = v.co
            # Swell the palm on both sides. Translating the whole knuckle row
            # forward made the inside of the fist look like an open hook.
            inner = smooth((y + 15.5) / 6.4)
            v.co.y += (3.6 * inner - 1.19) * bell(z - 35.6, 3.38)
            v.co.y += .42 * bell(z - 40.3, 2.8) - .48 * inner * bell(z - 32, 1.62)
            v.co.z += .43 * bell(z - 31.5, 2.2) * inner
    elif obj.name.startswith("Bust |"):
        expression(obj)
bpy.ops.object.select_all(action="DESELECT")
crown.select_set(True)
bpy.context.view_layer.objects.active = crown
bpy.ops.wm.save_as_mainfile(filepath=str(out / "Clive-FeltAndLeather.blend"), compress=True)
