"""One swept rotor and a continuous free surface over the 144 Hz wet-cake solve."""

from stage import *
from plan import *
from profile_dryer import PROFILE, HEIGHT, RADIUS, PITCH, RPM, SHAFT, HUB, skew
import numpy as np
import os


def paste_material():
    mat = material("Wet cake • cohesive mineral solids", "b19976", 0.319, grain=(94, 0.268, 0.0036))
    nt = mat.node_tree
    noise = nt.nodes["Noise Texture"]
    noise.inputs["Detail"].default_value = 6
    noise.inputs["Roughness"].default_value = 0.68
    tex = nt.nodes.new("ShaderNodeValToRGB")
    tex.location = (-430, 310)
    tex.color_ramp.elements[0].position = 0.24
    tex.color_ramp.elements[0].color = (*color("614422"), 1)
    tex.color_ramp.elements[1].position = 0.76
    tex.color_ramp.elements[1].color = (*color("af9066"), 1)
    surf = nt.nodes["Principled BSDF"]
    nt.links.new(noise.outputs["Fac"], tex.inputs[0])
    nt.links.new(tex.outputs[0], surf.inputs["Base Color"])
    surf.inputs["IOR"].default_value = 1.44
    surf.inputs["Coat Weight"].default_value = 0.60
    surf.inputs["Coat Roughness"].default_value = 0.129
    # Let the coarser wet patches glint between the fine grains.
    wet = nt.nodes.new("ShaderNodeTexNoise")
    wet.inputs["Scale"].default_value = 19
    wet.inputs["Detail"].default_value = 4
    wet.location = (-910, -502)
    nt.links.new(nt.nodes["Texture Coordinate"].outputs["Object"], wet.inputs[0])
    gloss = nt.nodes.new("ShaderNodeMapRange")
    gloss.location = (-387, -480)
    for k, val in enumerate((0.33, 0.68, 0.113, 0.391), 1):
        gloss.inputs[k].default_value = val
    nt.links.new(wet.outputs["Fac"], gloss.inputs[0])
    nt.links.new(gloss.outputs[0], surf.inputs["Roughness"])
    return mat


def envelope(o, mat):
    # Reconstruct a connected density surface. Material lobes can join and
    # separate freely as relaxed parcel neighbours change, even during peeling.
    g = bpy.data.node_groups.new("Viscoelastic cake • changing topology", "GeometryNodeTree")
    for direction in ("INPUT", "OUTPUT"):
        g.interface.new_socket(name="Geometry", in_out=direction, socket_type="NodeSocketGeometry")

    def node(t, x, y=180):
        n = g.nodes.new(t)
        n.location = (x, y)
        return n

    link = g.links.new
    start = node("NodeGroupInput", -960)
    pos = node("GeometryNodeInputPosition", -1380, -270)
    radius = node("GeometryNodeInputNamedAttribute", -934, 0)
    radius.data_type = "FLOAT"
    radius.inputs["Name"].default_value = "parcel_radius"
    mul = node("ShaderNodeMath", -710, 0)
    mul.operation = "MULTIPLY"
    link(radius.outputs["Attribute"], mul.inputs[0])
    # A single spatially uniform kernel. No angular or near-side culling.
    mul.name = "Volume control"
    mul.label = "Balanced reconstruction"
    mul.inputs[1].default_value = 1.72
    points = node("GeometryNodeMeshToPoints", -482)
    link(start.outputs[0], points.inputs["Mesh"])
    density = node("GeometryNodePointsToVolume", -257)
    density.inputs["Resolution Mode"].default_value = "Size"
    density.inputs["Voxel Size"].default_value = 0.014
    link(points.outputs["Points"], density.inputs["Points"])
    link(mul.outputs[0], density.inputs["Radius"])
    skin = node("GeometryNodeVolumeToMesh", -38)
    skin.inputs["Threshold"].default_value = 0.41
    skin.inputs["Adaptivity"].default_value = 0.0
    link(density.outputs["Volume"], skin.inputs["Volume"])
    smooth = node("GeometryNodeBlurAttribute", -26, -195)
    smooth.data_type = "FLOAT_VECTOR"
    link(pos.outputs["Position"], smooth.inputs["Value"])
    smooth.inputs["Iterations"].default_value = 6
    # Clip only the support of the interpolated fluid skin to the closed liner.
    # The physical centres already satisfy the cylindrical boundary conditions.
    offset = node("ShaderNodeVectorMath", 223, -163)
    offset.operation = "SUBTRACT"
    offset.inputs[1].default_value = (0, 0, HEIGHT)
    link(smooth.outputs[0], offset.inputs[0])
    radial = node("ShaderNodeVectorMath", 423, -95)
    radial.operation = "MULTIPLY"
    radial.inputs[1].default_value = (0, 1, 1)
    link(offset.outputs[0], radial.inputs[0])
    mag = node("ShaderNodeVectorMath", 637, -40)
    mag.operation = "LENGTH"
    link(radial.outputs[0], mag.inputs[0])
    normal = node("ShaderNodeVectorMath", 637, -209)
    normal.operation = "NORMALIZE"
    link(radial.outputs[0], normal.inputs[0])
    limit = node("ShaderNodeMath", 835, -37)
    limit.operation = "MINIMUM"
    link(mag.outputs["Value"], limit.inputs[0])
    limit.inputs[1].default_value = RADIUS - 0.001
    constrained = node("ShaderNodeVectorMath", 1050, -143)
    constrained.operation = "SCALE"
    link(normal.outputs[0], constrained.inputs[0])
    link(limit.outputs[0], constrained.inputs["Scale"])
    split = node("ShaderNodeSeparateXYZ", 222, -440)
    link(smooth.outputs[0], split.inputs[0])
    cap = node("ShaderNodeClamp", 425, -460)
    link(split.outputs[0], cap.inputs[0])
    cap.inputs[1].default_value = -2.030
    cap.inputs[2].default_value = 2.030
    base = node("ShaderNodeCombineXYZ", 637, -475)
    link(cap.outputs[0], base.inputs[0])
    base.inputs[2].default_value = HEIGHT
    restored = node("ShaderNodeVectorMath", 1265, -221)
    restored.operation = "ADD"
    link(base.outputs[0], restored.inputs[0])
    link(constrained.outputs[0], restored.inputs[1])
    pull = node("GeometryNodeSetPosition", 1500)
    link(skin.outputs["Mesh"], pull.inputs["Geometry"])
    link(restored.outputs[0], pull.inputs["Position"])
    shade = node("GeometryNodeSetShadeSmooth", 1720)
    link(pull.outputs[0], shade.inputs["Mesh"])
    apply = node("GeometryNodeSetMaterial", 1941)
    link(shade.outputs[0], apply.inputs["Geometry"])
    apply.inputs["Material"].default_value = mat
    output = node("NodeGroupOutput", 2144)
    link(apply.outputs[0], output.inputs[0])
    o.modifiers.new("Kneaded surface", "NODES").node_group = g


def charge(root):
    data = np.fromfile(CACHE / "paste.bin", dtype="<f4").reshape((STATES, 10500, 4))
    points = np.ascontiguousarray(data[:, :, [0, 2, 1]])
    # Orient the lifting side towards the back of the section, in full view.
    mat = paste_material()
    o = mesh("Wet cake • 10500 parcels", points[0].tolist(), [], mat, root)
    radius = o.data.attributes.new("parcel_radius", "FLOAT", "POINT")
    radius.data.foreach_set("value", data[0, :, 3].copy())
    for i, coords in enumerate(points):
        block = o.shape_key_add(name="Solve %03d" % i, from_mix=False)
        if i == 0:
            o.data.shape_keys.use_relative = False
        block.interpolation = "KEY_LINEAR"
        block.data.foreach_set("co", coords.ravel())
        assert abs(block.frame - 10 * i) < 0.01, (i, block.frame)
    envelope(o, mat)
    return o, ligaments(root, data, points)


def ligaments(root, data, points):
    """Necks form between separating clods until the solver drops the bond."""
    from clearance import bridges

    links = np.fromfile(CACHE / "ties.bin", dtype="<i4").reshape((-1, 3))
    pairs, ratio = bridges(data, links)
    n = int(np.bincount(pairs[:, 0]).max())
    radial = 6
    angle = np.arange(radial) * tau / radial
    rings = np.array([0.13, 0.34, 0.5, 0.66, 0.87])
    block = len(rings) * radial
    faces = []
    for k in range(n):
        for i in range(len(rings) - 1):
            base = k * block + i * radial
            for idx in range(radial):
                p = base + idx
                q = base + (idx + 1) % radial
                faces.append((p, q, q + radial, p + radial))
    mat = material("Liquid bridges", "ae8a55", 0.18, grain=(94, 0.15, 0.002))
    filaments = mesh(
        "Wet cake • tensile bridges", [(0, 0, 0)] * (n * block), faces, mat, root, smooth=True
    )
    for f in range(STATES):
        idx = pairs[:, 0] == f
        _, a, b = pairs[idx].T
        p, q = points[f, a], points[f, b]
        delta = q - p
        length = np.linalg.norm(delta, axis=1)
        axis = delta / length[:, None]
        cross = np.cross(
            axis, np.where((abs(axis[:, 0]) < 0.84)[:, None], (1.0, 0.0, 0.0), (0.0, 1.0, 0.0))
        )
        cross /= np.linalg.norm(cross, axis=1, keepdims=True)
        up = np.cross(axis, cross)
        radial_vec = (
            cross[:, None, :] * np.cos(angle)[None, :, None]
            + up[:, None, :] * np.sin(angle)[None, :, None]
        )
        strain = ratio[idx]
        # Stretch thins the middle, while the two ends merge into the free surface.
        thickness = np.minimum(data[f, a, 3], data[f, b, 3]) * 0.32 / np.sqrt(strain)
        thickness *= np.clip((strain - 2.26) / 0.12, 0.01, 1)
        radius = thickness[:, None] * np.array([2.15, 1.08, 0.72, 1.08, 2.15])
        centres = p[:, None, :] + delta[:, None, :] * rings[None, :, None]
        centres[:, :, 2] -= length[:, None] * 0.054 * np.sin(pi * rings)
        vs = centres[:, :, None, :] + radial_vec[:, None, :, :] * radius[:, :, None, None]
        co = np.zeros((n, block, 3), dtype=np.float32)
        co[: len(a)] = vs.reshape(len(a), block, 3)
        keyblock = filaments.shape_key_add(name="Strain %03d" % f, from_mix=False)
        if f == 0:
            filaments.data.shape_keys.use_relative = False
        keyblock.interpolation = "KEY_LINEAR"
        keyblock.data.foreach_set("co", co.ravel())
    return filaments


def paddle(j, blade, body, land, fillet):
    # The radial loft opens from a welded root to a full-width helical
    # plough. Front and back skins follow the same section table as knead.cpp.
    def at(x, r, edge):
        a = skew(j) * x + edge / r
        return V((x, r * sin(a), r * cos(a)))

    sides = 24
    v = []
    faces = []
    rows = []
    for r, width, back, front in PROFILE:
        row = []
        for edge in (back, front):
            ids = []
            for k in range(sides + 1):
                ids.append(len(v))
                v.append(at(width * (2 * k / sides - 1), r, edge))
            row.append(ids)
        rows.append(row)
    for (lo, hi), (a, b) in zip(rows, rows[1:]):
        for k in range(sides):
            faces.extend([(lo[k], lo[k + 1], a[k + 1], a[k]), (hi[k], b[k], b[k + 1], hi[k + 1])])
        faces.extend([(lo[0], a[0], b[0], hi[0]), (lo[-1], hi[-1], b[-1], a[-1])])
    for end, (lo, hi) in enumerate((rows[0], rows[-1])):
        for k in range(sides):
            q = (lo[k], lo[k + 1], hi[k + 1], hi[k])
            faces.append(q if end else q[::-1])
    blade_mesh = mesh("Paddle • swept shell", v, faces, body, blade)
    blade_mesh.data.materials.append(land)
    for f in blade_mesh.data.polygons:
        if f.index >= (len(PROFILE) - 3) * (sides * 2 + 2) and f.index < len(faces) - sides * 2:
            f.material_index = 1
        if f.index >= len(faces) - sides:
            f.material_index = 1
        f.use_smooth = (
            f.index < (len(PROFILE) - 1) * (sides * 2 + 2) and f.index % (sides * 2 + 2) < 2 * sides
        )
    bevel = blade_mesh.modifiers.new("Rolled edges", "BEVEL")
    bevel.width = 0.0042
    bevel.segments = 3
    bevel.angle_limit = 0.46
    bevel.harden_normals = True
    # Close-fitting scraper land and the long weld at the rolled heel.
    for r, edge, radius in [
        (0.193, -0.063, 0.006),
        (0.193, 0.063, 0.006),
        (0.807, 0.116, 0.0021),
        (0.807, -0.081, 0.0021),
    ]:
        width = 0.119 if r < 0.2 else 0.205
        tube(
            [at(width * (q / 18 - 1), r, edge) for q in range(37)],
            radius,
            fillet,
            blade,
            "Seam • swept edge",
        )
    for side in (-1, 1):
        tube(
            [at(0.119 * side, 0.193, q * 0.0063) for q in range(-10, 11)],
            0.006,
            fillet,
            blade,
            "Seat • continuous weld",
        )
        # A small fillet along the hollow shell's perimeter.
        for edge in (2, 3):
            tube(
                [at(side * row[1], row[0], row[edge]) for row in PROFILE[1:-2]],
                0.0024,
                fillet,
                blade,
                "Formed return",
            )
    # Flush-recessed retaining heads on the trailing face of the hardfaced tip.
    screws = Fabrication()
    for x in (-0.148, -0.05, 0.05, 0.148):
        p = at(x, 0.802, -0.0867)
        w = (at(x + 0.001, 0.802, -0.0867) - p).cross(at(x, 0.803, -0.0856) - p).normalized()
        screws.rod(p - 0.003 * w, p + 0.002 * w, 0.013, iron, 32)
        screws.rod(p - 0.002 * w, p + 0.0027 * w, 0.0106, chrome, 24)
        screws.rod(p + 0.0022 * w, p + 0.00284 * w, 0.0054, black, 6)
    screws.finish("Scraper • countersunk heads", blade)


def agitator(root):
    shaft = obj("D • rotor", None, (0, 0, HEIGHT), root)
    # Reflect both metal and solve together. Material now rises on the far
    # side so the cutaway reveals the paddle without discarding any mass.
    shaft.scale.y = -1
    bed, necks = charge(root)
    a = Fabrication()
    body = material("Rotor • satin stainless", "aab8bd", 0.294, 0.815, grain=(93, 0.089, 0.00086))
    lip = material(
        "Rotor • replaceable hardface", "596771", 0.213, 0.78, grain=(203, 0.12, 0.00049)
    )
    seam = material("Ground weld", "9c9284", 0.318, 0.75, grain=(141, 0.3, 0.0013))
    a.rod((-2.31, 0, 0), (2.31, 0, 0), SHAFT, body, 96)
    for j in range(9):
        x = (j - 4) * PITCH
        a.rod((x - 0.142, 0, 0), (x + 0.142, 0, 0), HUB, body, 96)
        for side in (-1, 1):
            u = x + side * 0.142
            for k in range(7):
                d = (k + 1) * 0.003
                a.rod(
                    (u + side * (d - 0.0033), 0, 0),
                    (u + side * d, 0, 0),
                    HUB - 0.003 * k,
                    seam if k == 6 else body,
                    80,
                )
            blade = obj("Station %02d • %s" % (j, side), None, (x, 0, 0), shaft)
            blade.rotation_euler.x = j * pi / 3 + (pi if side < 0 else 0)
            paddle(j, blade, body, lip, seam)
    a.finish("Shaft • 338 mm and hubs", shaft)
    for i in UNITS["hall"]:
        for f in span(i):
            t = cache_frame(i, f) if i in INTERNAL else 0
            assert 0 <= t < STATES
            key(bed.data.shape_keys, "eval_time", f, 10 * t)
            key(necks.data.shape_keys, "eval_time", f, 10 * t)
            key(shaft, "rotation_euler", f, (tau * RPM / 60 * t / 24, 0, 0))
            for o in (bed, necks):
                key(o, "hide_render", f, i not in INTERNAL)
                key(o, "hide_viewport", f, i not in INTERNAL)
    control = bed.modifiers[0].node_group.nodes["Volume control"].inputs[1]
    if not os.getenv("CALIBRATE"):
        factors = json.loads((CACHE / "balance.json").read_text())["factors"]
        assert len(factors) == STATES
        for i in sorted(INTERNAL):
            for f in range(span(i)[0], span(i)[1] + 1):
                key(control, "default_value", f, factors[cache_frame(i, f)])
    # Python-inserted keys can use Bézier handles despite the UI preference.
    # Enforce a one-to-one cache clock, including the first frame after a cut.
    for driven in (bed.data.shape_keys, necks.data.shape_keys, shaft):
        for layer in driven.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for k in curve.keyframe_points:
                            k.interpolation = "LINEAR"
                        curve.update()
