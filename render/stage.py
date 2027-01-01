import math

import bpy
from mathutils import Vector

GPU_BACKENDS = ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI")


def smooth(t, start, end):
    x = min(max((t - start) / (end - start), 0.0), 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def enable_gpu():
    preferences = bpy.context.preferences.addons["cycles"].preferences
    offered = {item[0] for item in preferences.get_device_types(bpy.context)}
    for backend in GPU_BACKENDS:
        if backend not in offered:
            continue
        preferences.compute_device_type = backend
        preferences.get_devices()
        for device in preferences.devices:
            device.use = device.type == backend
        if any(device.use for device in preferences.devices):
            return True
    return False


def setup_render(width, height, samples):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    on_gpu = enable_gpu()
    scene.cycles.device = "GPU" if on_gpu else "CPU"
    scene.cycles.samples = samples
    scene.cycles.adaptive_threshold = 0.015
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.denoising_use_gpu = on_gpu
    scene.cycles.max_bounces = 8
    scene.cycles.transparent_max_bounces = 16
    scene.render.use_persistent_data = True
    scene.render.film_transparent = True
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.0


def setup_light(center, radius):
    world = bpy.data.worlds.new("world")
    bpy.context.scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.78, 0.85, 1.0, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.32
    lamps = (
        ((-0.9, -1.1, 1.5), 1.0, 9.0),
        ((1.5, -0.5, 1.0), 0.8, 5.5),
        ((0.3, 1.5, 1.3), 1.1, 9.0),
        ((-1.5, 0.9, 0.7), 0.7, 5.0),
    )
    for direction, size, strength in lamps:
        offset = Vector(direction).normalized() * radius * 3.0
        data = bpy.data.lights.new("lamp", "AREA")
        data.shape = "DISK"
        data.size = radius * 1.9 * size
        data.energy = strength * radius * radius * 4.6
        lamp = bpy.data.objects.new("lamp", data)
        lamp.location = Vector(center) + offset
        lamp.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(lamp)


def setup_floor(height=0.0):
    bpy.ops.mesh.primitive_plane_add(size=6000, location=(86, 100, height))
    floor = bpy.context.active_object
    floor.is_shadow_catcher = True
    return floor


def setup_camera(target, direction, distance, lens=70.0):
    data = bpy.data.cameras.new("camera")
    data.lens = lens
    data.clip_end = 20000
    camera = bpy.data.objects.new("camera", data)
    bpy.context.scene.collection.objects.link(camera)
    bpy.context.scene.camera = camera
    aim(camera, target, direction, distance)
    return camera


def aim(camera, target, direction, distance):
    offset = Vector(direction).normalized() * distance
    camera.location = Vector(target) + offset
    camera.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()


class Group:
    def __init__(self, objects):
        self.objects = list(objects)
        self.home = [obj.location.copy() for obj in self.objects]

    def __add__(self, other):
        return Group(self.objects + other.objects)

    def shift(self, offset):
        for obj, home in zip(self.objects, self.home):
            obj.location = home + Vector(offset)

    def visible(self, value):
        for obj in self.objects:
            obj.hide_render = not value

    def duplicate(self, offset):
        copies = []
        for obj in self.objects:
            copy = obj.copy()
            copy.location = obj.location + Vector(offset)
            bpy.context.scene.collection.objects.link(copy)
            copies.append(copy)
        return Group(copies)


def spin(wheels, angle):
    for wheel in wheels:
        wheel.rotation_euler = (0, -angle, 0)


def reveal(tubes, amount):
    for tube in tubes:
        tube.data.bevel_factor_end = max(amount, 0.0001)
        tube.hide_render = amount <= 0.001


def glow(materials, strength):
    for material in materials:
        material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = strength


def cut_away(obj, low, high):
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    cutter = bpy.context.active_object
    cutter.location = (Vector(low) + Vector(high)) / 2
    cutter.scale = Vector(high) - Vector(low)
    cutter.hide_render = True
    modifier = obj.modifiers.new("cut", "BOOLEAN")
    modifier.operation = "DIFFERENCE"
    modifier.solver = "EXACT"
    modifier.object = cutter


def turns(count):
    return 2 * math.pi * count
