import math
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

MODELS = Path(__file__).resolve().parent.parent / "models"

PANEL_LIFT = 8.0
PANEL_INNER_FACE = 2.8
FILTER_THICKNESS = 1.4
FAN_SIZE = 80.0
FAN_DEPTH = 25.0
FAN_FRONT = PANEL_INNER_FACE + FILTER_THICKNESS
FAN_CENTERS_X = (43.0, 129.0)
FAN_CENTER_Z = 56.0
FAN_HOLE_OFFSET = 35.75
SCREW_X = (24.0, 148.0)
SCREW_Z = (12.5, 99.5)
SPARK_ORIGIN = Vector((11.0, 42.0, 13.0))
SPARK_SIZE = Vector((150.0, 150.0, 50.5))
PAD_THICKNESS = 1.0
HEATSINK_SIZE = Vector((120.0, 150.0, 20.0))
STACK_PITCH = 104.0

AXIS_Z = Matrix.Identity(4)
AXIS_Y = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
AXIS_MINUS_Y = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def principled(name, color, roughness, metallic=0.0, **inputs):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    for key, value in inputs.items():
        shader.inputs[key.replace("_", " ")].default_value = value
    return material


def metal_foam():
    material = principled("metal foam", (0.60, 0.47, 0.29), 0.32, 1.0)
    tree = material.node_tree
    shader = tree.nodes["Principled BSDF"]
    coordinates = tree.nodes.new("ShaderNodeTexCoord")
    cells = tree.nodes.new("ShaderNodeTexVoronoi")
    cells.feature = "DISTANCE_TO_EDGE"
    cells.inputs["Scale"].default_value = 0.52
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.10
    ramp.color_ramp.elements[0].color = (0.66, 0.53, 0.34, 1)
    ramp.color_ramp.elements[1].position = 0.30
    ramp.color_ramp.elements[1].color = (0.035, 0.026, 0.016, 1)
    bump = tree.nodes.new("ShaderNodeBump")
    bump.invert = True
    bump.inputs["Strength"].default_value = 0.9
    bump.inputs["Distance"].default_value = 1.2
    tree.links.new(coordinates.outputs["Object"], cells.inputs["Vector"])
    tree.links.new(cells.outputs["Distance"], ramp.inputs["Fac"])
    tree.links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
    tree.links.new(cells.outputs["Distance"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    return material


def see_through(name, color, opacity):
    material = principled(name, color, 0.6)
    material.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = opacity
    return material


def tinted_by_object(name):
    material = principled(name, (0, 0, 0), 0.5, Emission_Strength=0.9)
    tree = material.node_tree
    info = tree.nodes.new("ShaderNodeObjectInfo")
    shader = tree.nodes["Principled BSDF"]
    tree.links.new(info.outputs["Color"], shader.inputs["Base Color"])
    tree.links.new(info.outputs["Color"], shader.inputs["Emission Color"])
    tree.links.new(info.outputs["Alpha"], shader.inputs["Alpha"])
    return material


def build_materials():
    return {
        "petg": principled("black PETG", (0.010, 0.0105, 0.012), 0.34, Coat_Weight=0.2),
        "beige": principled("fan frame", (0.66, 0.50, 0.33), 0.5),
        "brown": principled("fan blades", (0.17, 0.055, 0.032), 0.42),
        "rubber": principled("rubber mount", (0.34, 0.125, 0.085), 0.6),
        "label": principled("fan hub label", (0.05, 0.09, 0.28), 0.35),
        "filter": principled("filter frame", (0.060, 0.045, 0.040), 0.65),
        "mesh": see_through("filter mesh", (0.02, 0.02, 0.022), 0.62),
        "champagne": principled("champagne metal", (0.68, 0.54, 0.35), 0.28, 1.0),
        "foam": metal_foam(),
        "gloss": principled("gloss black", (0.012, 0.011, 0.010), 0.08),
        "port": principled("port", (0.002, 0.002, 0.002), 0.5),
        "anodized": principled("anodized aluminium", (0.045, 0.047, 0.052), 0.34, 0.75),
        "pad": principled("thermal pad", (0.22, 0.42, 0.62), 0.75),
        "brass": principled("brass", (0.83, 0.57, 0.20), 0.25, 1.0),
        "steel": principled("steel", (0.55, 0.56, 0.58), 0.25, 1.0),
        "screw": principled("black screw", (0.03, 0.03, 0.033), 0.3, 0.8),
        "cable": principled("cable", (0.018, 0.018, 0.020), 0.55),
        "plug": principled("plug", (0.030, 0.030, 0.033), 0.4),
        "white": principled("dial mark", (0.82, 0.82, 0.84), 0.45),
        "green led": principled("green led", (0.03, 0.55, 0.12), 0.3, Emission_Color=(0.05, 0.9, 0.2, 1), Emission_Strength=1.5),
        "amber led": principled("amber led", (0.85, 0.35, 0.02), 0.3, Emission_Color=(1.0, 0.42, 0.03, 1), Emission_Strength=1.5),
        "handle": principled("tool handle", (0.05, 0.16, 0.42), 0.45),
        "hot tip": principled("hot tip", (0.62, 0.42, 0.30), 0.3, 1.0, Emission_Color=(1.0, 0.25, 0.05, 1), Emission_Strength=0.35),
        "air": tinted_by_object("air"),
    }


def link(mesh, name, material, smooth_angle=35.0):
    mesh.materials.clear()
    mesh.materials.append(material)
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=math.radians(smooth_angle))
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def mesh_from_bmesh(builder, name):
    bmesh.ops.recalc_face_normals(builder, faces=builder.faces)
    mesh = bpy.data.meshes.new(name)
    builder.to_mesh(mesh)
    builder.free()
    return mesh


def circle(cx, cy, radius, segments=64):
    return [(cx + radius * math.cos(a), cy + radius * math.sin(a)) for a in (2 * math.pi * i / segments for i in range(segments))]


def rounded_rectangle(x0, y0, x1, y1, radius, segments=10):
    corners = ((x1 - radius, y1 - radius, 0), (x0 + radius, y1 - radius, 90), (x0 + radius, y0 + radius, 180), (x1 - radius, y0 + radius, 270))
    return [
        (cx + radius * math.cos(math.radians(start + 90 * i / segments)), cy + radius * math.sin(math.radians(start + 90 * i / segments)))
        for cx, cy, start in corners
        for i in range(segments + 1)
    ]


def prism(name, loops, depth, material, axis=AXIS_Z, offset=(0, 0, 0), bevel=0.0):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "2D"
    curve.fill_mode = "BOTH"
    curve.extrude = depth / 2 - bevel
    curve.bevel_depth = bevel
    curve.offset = -bevel
    for loop in loops:
        spline = curve.splines.new("POLY")
        spline.points.add(len(loop) - 1)
        for point, (x, y) in zip(spline.points, loop):
            point.co = (x, y, 0, 1)
        spline.use_cyclic_u = True
    source = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(source)
    evaluated = source.evaluated_get(bpy.context.evaluated_depsgraph_get())
    builder = bmesh.new()
    builder.from_mesh(evaluated.to_mesh())
    evaluated.to_mesh_clear()
    bpy.data.objects.remove(source)
    bpy.data.curves.remove(curve)
    bmesh.ops.remove_doubles(builder, verts=builder.verts, dist=1e-4)
    builder.transform(Matrix.Translation(offset) @ axis @ Matrix.Translation((0, 0, depth / 2)))
    return link(mesh_from_bmesh(builder, name), name, material)


def boxes(name, bounds, material):
    builder = bmesh.new()
    for low, high in bounds:
        size = Vector(high) - Vector(low)
        center = (Vector(high) + Vector(low)) / 2
        bmesh.ops.create_cube(builder, size=1.0, matrix=Matrix.Translation(center) @ Matrix.Diagonal((*size, 1.0)))
    return link(mesh_from_bmesh(builder, name), name, material)


def lathe(name, profile, material, axis=AXIS_Z, offset=(0, 0, 0), segments=40):
    builder = bmesh.new()
    rings = []
    for radius, height in profile:
        rings.append([builder.verts.new((radius * math.cos(a), radius * math.sin(a), height)) for a in (2 * math.pi * i / segments for i in range(segments))])
    for lower, upper in zip(rings, rings[1:]):
        for i in range(segments):
            builder.faces.new((lower[i], lower[(i + 1) % segments], upper[(i + 1) % segments], upper[i]))
    builder.faces.new(rings[0])
    builder.faces.new(rings[-1])
    builder.transform(Matrix.Translation(offset) @ axis)
    return link(mesh_from_bmesh(builder, name), name, material)


def join(name, objects):
    target = objects[0]
    with bpy.context.temp_override(active_object=target, object=target, selected_editable_objects=objects, selected_objects=objects):
        bpy.ops.object.join()
    target.name = name
    return target


def set_origin(obj, origin):
    obj.data.transform(Matrix.Translation(-Vector(origin)))
    obj.location = origin
    return obj


def printed_part(file_name, name, materials, lift=0.0):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.wm.stl_import(filepath=str(MODELS / file_name))
    imported = bpy.context.selected_objects[0]
    mesh = imported.data
    mesh.transform(imported.matrix_world)
    mesh.transform(Matrix.Translation((0, 0, lift)))
    bpy.data.objects.remove(imported)
    return link(mesh, name, materials["petg"], 30.0)


def chassis(materials):
    return printed_part("tengwar-dgx-chassis.stl", "chassis", materials)


def front_panel(materials):
    return printed_part("tengwar-dgx-front-panel.stl", "front panel", materials, PANEL_LIFT)


def dust_filter(center_x, materials):
    x0, z0 = center_x - 40, FAN_CENTER_Z - 40
    holes = [circle(center_x + sx * FAN_HOLE_OFFSET, FAN_CENTER_Z + sz * FAN_HOLE_OFFSET, 2.3, 24) for sx in (-1, 1) for sz in (-1, 1)]
    frame = prism("filter frame", [rounded_rectangle(x0, z0, x0 + 80, z0 + 80, 3), rounded_rectangle(x0 + 8, z0 + 8, x0 + 72, z0 + 72, 8), *holes], FILTER_THICKNESS, materials["filter"], AXIS_Y, (0, PANEL_INNER_FACE, 0))
    mesh = prism("filter mesh", [rounded_rectangle(x0 + 7, z0 + 7, x0 + 73, z0 + 73, 8)], 0.3, materials["mesh"], AXIS_Y, (0, PANEL_INNER_FACE + 0.6, 0))
    return [frame, mesh]


def fan_frame(center_x, materials):
    cz, half = FAN_CENTER_Z, FAN_SIZE / 2
    outline = rounded_rectangle(center_x - half, cz - half, center_x + half, cz + half, 4.5)
    bore = circle(center_x, cz, 37.6, 96)
    holes = [circle(center_x + sx * FAN_HOLE_OFFSET, cz + sz * FAN_HOLE_OFFSET, 2.2, 24) for sx in (-1, 1) for sz in (-1, 1)]
    flange = 4.4
    back = FAN_FRONT + FAN_DEPTH
    pieces = [
        prism("front flange", [outline, bore, *holes], flange, materials["beige"], AXIS_Y, (0, FAN_FRONT, 0), 0.4),
        prism("back flange", [outline, bore, *holes], flange, materials["beige"], AXIS_Y, (0, back - flange, 0), 0.4),
        prism("barrel", [barrel_outline(center_x, cz), bore], FAN_DEPTH - 2 * flange + 0.2, materials["beige"], AXIS_Y, (0, FAN_FRONT + flange - 0.1, 0)),
        prism("motor seat", [circle(center_x, cz, 15.2)], 3.2, materials["beige"], AXIS_Y, (0, back - 3.3, 0), 0.5),
    ]
    for index in range(4):
        angle = math.radians(28 + 90 * index)
        direction, normal = Vector((math.cos(angle), math.sin(angle))), Vector((-math.sin(angle), math.cos(angle)))
        start, end = direction * 10.0 + normal * 5.5, direction * 38.2 - normal * 2.0
        strut = (end - start).normalized()
        side = Vector((-strut.y, strut.x)) * 1.7
        loop = [(center_x + p.x, cz + p.y) for p in (start + side, start - side, end - side, end + side)]
        pieces.append(prism("strut", [loop], 3.6, materials["beige"], AXIS_Y, (0, back - 3.7, 0), 0.3))
    frame = join("fan frame", pieces)
    sticker = prism("fan label", [circle(center_x, cz, 12.6)], 0.3, materials["brown"], AXIS_Y, (0, back - 0.15, 0))
    half_disc = [(center_x + 12.6 * math.cos(math.radians(a)), cz + 12.6 * math.sin(math.radians(a))) for a in range(200, 341, 4)]
    stripe = prism("fan label stripe", [half_disc], 0.35, materials["label"], AXIS_Y, (0, back - 0.12, 0))
    return [frame, sticker, stripe]


def barrel_outline(cx, cz):
    points = []
    for step in range(144):
        angle = 2 * math.pi * step / 144
        c, s = math.cos(angle), math.sin(angle)
        square = 39.4 / max(abs(c), abs(s))
        radius = min(square, 40.6)
        points.append((cx + radius * c, cz + radius * s))
    return points


def impeller(center_x, materials):
    builder = bmesh.new()
    radial, chord = 12, 12
    for blade in range(7):
        base = 2 * math.pi * blade / 7
        sides = []
        for thickness in (-0.75, 0.75):
            grid = []
            for i in range(radial + 1):
                f = i / radial
                radius = 14.5 + f * 21.6
                sweep = 0.50 * f * f
                span = math.radians(40 + 6 * f)
                row = []
                for j in range(chord + 1):
                    g = j / chord
                    angle = base + sweep + (g - 0.5) * span
                    lift = (0.5 - g) * (14.5 - 3.5 * f) + 1.6 * math.sin(math.pi * g)
                    edge = math.sin(math.pi * min(max(g, 0.02), 0.98)) ** 0.5
                    row.append(builder.verts.new((radius * math.cos(angle), 12.0 + lift + thickness * edge, radius * math.sin(angle))))
                grid.append(row)
            sides.append(grid)
        for grid in sides:
            for i in range(radial):
                for j in range(chord):
                    builder.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
        low, high = sides
        rim = [(0, j) for j in range(chord + 1)] + [(i, chord) for i in range(1, radial + 1)] + [(radial, j) for j in range(chord - 1, -1, -1)] + [(i, 0) for i in range(radial - 1, 0, -1)]
        for (a, b), (c, d) in zip(rim, rim[1:] + rim[:1]):
            builder.faces.new((low[a][b], low[c][d], high[c][d], high[a][b]))
    blades = link(mesh_from_bmesh(builder, "blades"), "blades", materials["brown"], 50.0)
    hub = lathe("hub", [(0.5, 2.2), (12.5, 2.2), (14.6, 4.2), (14.8, 20.5), (0.5, 20.5)], materials["brown"], AXIS_Y)
    wheel = join("impeller", [blades, hub])
    wheel.location = (center_x, FAN_FRONT, FAN_CENTER_Z)
    return wheel


def rubber_mounts(center_x, materials):
    profile = [(0.4, -4.0), (2.2, -3.7), (4.6, -2.5), (5.5, -1.5), (5.5, -0.7), (1.9, -0.6), (1.9, 9.4), (2.9, 10.4), (2.7, 12.4), (1.5, 13.6), (1.5, 20.5), (2.2, 21.6), (1.9, 23.4), (0.4, 23.8)]
    return [
        lathe("rubber mount", profile, materials["rubber"], AXIS_Y, (center_x + sx * FAN_HOLE_OFFSET, -0.75, FAN_CENTER_Z + sz * FAN_HOLE_OFFSET), 28)
        for sx in (-1, 1)
        for sz in (-1, 1)
    ]


def threaded_insert(x, z, materials):
    profile = [(1.5, 0.0), (2.2, 0.0), (2.5, 0.5), (2.5, 1.9), (2.15, 2.1), (2.15, 2.7), (2.5, 2.9), (2.5, 4.4), (2.2, 5.0), (1.5, 5.0), (1.5, 0.4)]
    return lathe("threaded insert", profile, materials["brass"], AXIS_Y, (x, 2.75, z), 32)


def screw(x, z, materials):
    head = lathe("screw head", [(0.3, -0.9), (1.9, -0.85), (2.6, -0.2), (2.75, 0.6), (2.75, 1.65), (1.45, 1.7), (1.45, 7.6), (0.9, 8.0)], materials["screw"], AXIS_Y, (x, 0, z), 32)
    recess = boxes("screw recess", [((x - 1.5, -0.96, z - 0.3), (x + 1.5, 0.2, z + 0.3)), ((x - 0.3, -0.96, z - 1.5), (x + 0.3, 0.2, z + 1.5))], materials["port"])
    return [head, recess]


def soldering_iron(materials):
    tip = lathe("iron tip", [(0.9, 0.0), (1.4, 1.0), (1.4, 3.0), (3.2, 9.0), (3.2, 26.0)], materials["hot tip"], AXIS_MINUS_Y)
    sleeve = lathe("iron sleeve", [(3.4, 26.0), (4.6, 27.0), (4.6, 62.0), (3.4, 62.5)], materials["steel"], AXIS_MINUS_Y)
    handle = lathe("iron handle", [(6.0, 62.5), (9.5, 64.0), (8.2, 76.0), (8.6, 130.0), (6.0, 150.0), (2.5, 152.0)], materials["handle"], AXIS_MINUS_Y)
    return [tip, sleeve, handle]


def spark(materials):
    ox, oy, oz = SPARK_ORIGIN
    sx, sy, sz = SPARK_SIZE
    wall = 4.2
    shell = prism("spark shell", [rounded_rectangle(ox, oz, ox + sx, oz + sz, 2.5), rounded_rectangle(ox + wall, oz + 1.2, ox + sx - wall, oz + sz - 1.2, 1.2)], sy - 1.0, materials["champagne"], AXIS_Y, (0, oy + 0.5, 0), 0.4)
    core = boxes("spark core", [((ox + wall - 0.5, oy + 7, oz + 1), (ox + sx - wall + 0.5, oy + sy - 7, oz + sz - 1))], materials["gloss"])
    window_left = rounded_rectangle(ox + 7.3, oz + 5.4, ox + 33.4, oz + 45.0, 6)
    window_right = rounded_rectangle(ox + sx - 33.4, oz + 5.4, ox + sx - 7.3, oz + 45.0, 6)
    outline = rounded_rectangle(ox + wall, oz + 1.2, ox + sx - wall, oz + sz - 1.2, 1.2)
    front = prism("spark front", [outline, window_left, window_right], 7.0, materials["foam"], AXIS_Y, (0, oy, 0))
    bars = [
        prism("spark handle", [rounded_rectangle(x, oz + 7.0, x + 10.2, oz + 43.4, 5)], 6.0, materials["champagne"], AXIS_Y, (0, oy + 0.6, 0), 1.6)
        for x in (ox + 8.6, ox + sx - 18.8)
    ]
    strip = rounded_rectangle(ox + 12.0, oz + 5.4, ox + 139.3, oz + 22.6, 3.5)
    rear = prism("spark rear", [outline, strip], 7.0, materials["foam"], AXIS_Y, (0, oy + sy - 7.0, 0))
    plate = prism("spark port plate", [strip], 2.0, materials["gloss"], AXIS_Y, (0, oy + sy - 3.4, 0))
    return [shell, core, front, *bars, rear, plate, *spark_ports(ox + sx, oy + sy - 1.35, oz, materials)]


def spark_ports(right, face, base, materials):
    ports = [prism("power button", [rounded_rectangle(right - 18.2, base + 9.6, right - 14.8, base + 18.4, 1.6)], 0.5, materials["champagne"], AXIS_Y, (0, face - 0.1, 0))]
    for left in USB_C_OFFSETS:
        ports.append(prism("usb-c", [rounded_rectangle(right - left - 1.7, base + 9.4, right - left + 1.7, base + 18.6, 1.6)], 0.3, materials["steel"], AXIS_Y, (0, face - 0.1, 0)))
        ports.append(prism("usb-c opening", [rounded_rectangle(right - left - 1.2, base + 9.9, right - left + 1.2, base + 18.1, 1.1)], 0.3, materials["port"], AXIS_Y, (0, face, 0)))
    hdmi = [(right - 69.5, base + 14.0), (right - 69.5, base + 11.8), (right - 67.0, base + 9.6), (right - 57.5, base + 9.6), (right - 55.0, base + 11.8), (right - 55.0, base + 14.0)]
    ports.append(prism("hdmi", [hdmi], 0.3, materials["port"], AXIS_Y, (0, face, 0)))
    ports.append(boxes("ethernet", [((right - 89.0, face, base + 7.6), (right - 76.6, face + 0.3, base + 17.0)), ((right - 86.0, face, base + 17.0), (right - 79.6, face + 0.3, base + 19.4))], materials["port"]))
    ports.append(boxes("qsfp", [((right - 114.6, face, base + 8.0), (right - 96.2, face + 0.3, base + 19.4)), ((right - 134.0, face, base + 8.0), (right - 115.6, face + 0.3, base + 19.4))], materials["port"]))
    return ports


USB_C_OFFSETS = (24.0, 31.3, 38.6, 45.9)


def heatsink_base():
    return SPARK_ORIGIN.z + SPARK_SIZE.z + PAD_THICKNESS


def thermal_pad(materials):
    x0 = SPARK_ORIGIN.x + (SPARK_SIZE.x - HEATSINK_SIZE.x) / 2
    z = SPARK_ORIGIN.z + SPARK_SIZE.z
    return boxes("thermal pad", [((x0, SPARK_ORIGIN.y, z), (x0 + HEATSINK_SIZE.x, SPARK_ORIGIN.y + HEATSINK_SIZE.y, z + PAD_THICKNESS))], materials["pad"])


def heatsink(materials):
    x0 = SPARK_ORIGIN.x + (SPARK_SIZE.x - HEATSINK_SIZE.x) / 2
    y0, z0 = SPARK_ORIGIN.y, heatsink_base()
    bounds = [((x0, y0, z0), (x0 + HEATSINK_SIZE.x, y0 + HEATSINK_SIZE.y, z0 + 3.0))]
    pitch = (HEATSINK_SIZE.x - 1.3) / 23
    row = HEATSINK_SIZE.y / 13
    for fin in range(24):
        for segment in range(13):
            x, y = x0 + fin * pitch, y0 + segment * row
            bounds.append(((x, y + (0.0 if segment == 0 else 0.9), z0 + 2.9), (x + 1.3, y + row - (0.0 if segment == 12 else 0.9), z0 + HEATSINK_SIZE.z)))
    return boxes("heatsink", bounds, materials["anodized"])


def tube(name, points, radius, material):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 5
    curve.resolution_u = 24
    curve.use_fill_caps = True
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for point, position in zip(spline.bezier_points, points):
        point.co = position
        point.handle_left_type = point.handle_right_type = "AUTO"
    curve.materials.append(material)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def fan_lead(side, points, materials):
    mirrored = [(x if side < 0 else 172.0 - x, y, z) for x, y, z in points]
    return tube("fan lead", mirrored, 2.0, materials["cable"])


def air_arrow(materials):
    return lathe("air arrow", [(0.2, -13.0), (1.3, -12.0), (1.5, 2.0), (4.2, 2.2), (0.2, 11.0)], materials["air"], AXIS_Y, segments=16)


def plug(name, center, size, material):
    low = Vector(center) - Vector(size) / 2
    return boxes(name, [(low, low + Vector(size))], material)


def controller(center, materials):
    x, y, z = center
    body = prism("controller body", [rounded_rectangle(x - 10.5, y - 24, x + 10.5, y + 24, 4)], 15.0, materials["plug"], offset=(0, 0, z), bevel=1.6)
    dial = lathe("controller dial", [(4.4, 0.0), (4.2, 6.5), (3.6, 7.0), (0.3, 7.0)], materials["cable"], offset=(x, y + 5.0, z + 15.0))
    mark = boxes("controller mark", [((x - 0.4, y + 5.2, z + 22.0), (x + 0.4, y + 8.8, z + 22.15))], materials["white"])
    button = lathe("controller button", [(2.0, 0.0), (2.0, 1.6), (0.3, 1.8)], materials["cable"], offset=(x, y - 5.5, z + 14.9))
    green = lathe("controller green", [(1.5, 0.0), (1.3, 1.2), (0.2, 1.6)], materials["green led"], offset=(x - 5.5, y + 16.5, z + 14.9))
    amber = lathe("controller amber", [(1.5, 0.0), (1.3, 1.2), (0.2, 1.6)], materials["amber led"], offset=(x + 5.5, y + 16.5, z + 14.9))
    return [body, dial, mark, button, green, amber]
