from dataclasses import dataclass
from typing import Callable

import bpy
from mathutils import Vector

import parts
import stage
from stage import Group, smooth


CONTROLLER_LIGHT_COLORS = ((250, 192, 138), (226, 140, 66), (158, 232, 172), (72, 190, 98))


@dataclass
class Callout:
    number: int
    anchor: tuple[float, float, float]
    offset: tuple[int, int]


@dataclass
class Scene:
    frames: int
    pose: Callable[[float], None]
    hold: int = 24
    callouts: tuple["Callout", ...] = ()
    accents: tuple[tuple[int, int, int], ...] = ()


class Build:
    def __init__(self):
        self.materials = parts.build_materials()
        self.wheels = []

    def chassis(self):
        return Group([parts.chassis(self.materials)])

    def panel(self):
        return Group([parts.front_panel(self.materials)])

    def filters(self):
        return Group([obj for x in parts.FAN_CENTERS_X for obj in parts.dust_filter(x, self.materials)])

    def fans(self):
        objects = []
        for x in parts.FAN_CENTERS_X:
            wheel = parts.impeller(x, self.materials)
            self.wheels.append(wheel)
            objects += [*parts.fan_frame(x, self.materials), wheel]
        return Group(objects)

    def mounts(self):
        return Group([obj for x in parts.FAN_CENTERS_X for obj in parts.rubber_mounts(x, self.materials)])

    def screws(self):
        return [Group(parts.screw(x, z, self.materials)) for x in parts.SCREW_X for z in parts.SCREW_Z]

    def inserts(self):
        return [Group([parts.threaded_insert(x, z, self.materials)]) for x in parts.SCREW_X for z in parts.SCREW_Z]

    def spark(self):
        return Group(parts.spark(self.materials))

    def pad(self):
        return Group([parts.thermal_pad(self.materials)])

    def heatsink(self):
        return Group([parts.heatsink(self.materials)])

    def leads(self):
        path = [(13, 30, 80), (17, 42, 77), (18, 70, 75), (18, 130, 75), (18, 198, 75)]
        return Group([parts.fan_lead(side, path, self.materials) for side in (-1, 1)])

    def finished_case(self):
        group = self.chassis() + self.panel() + self.filters() + self.fans() + self.mounts()
        group += self.spark() + self.pad() + self.heatsink()
        for screw in self.screws():
            group += screw
        return group


def frame_view(center, radius, direction, distance, target=None, floor=0.0, lens=70.0):
    stage.setup_light(center, radius)
    stage.setup_floor(floor)
    return stage.setup_camera(target or center, direction, distance, lens)


def hero():
    build = Build()
    case = build.finished_case()
    for level in (1, 2):
        case.duplicate((0, 0, level * parts.STACK_PITCH))
    case.duplicate((-235, -70, 0))
    frame_view((-10, 70, 130), 230, (-0.55, -1, 0.36), 1420, (-26, 60, 132))
    return Scene(1, lambda t: stage.spin(build.wheels, 0.3))


def exploded():
    build = Build()
    build.chassis()
    panel, filters, fans, mounts = build.panel(), build.filters(), build.fans(), build.mounts()
    spark, pad, heatsink, screws, inserts = build.spark(), build.pad(), build.heatsink(), build.screws(), build.inserts()
    frame_view((86, 70, 60), 260, (-1, -0.62, 0.55), 1500, (86, 62, 40))

    def pose(t):
        opening = smooth(t, 0.02, 0.24)
        fan_gap = opening * (1 - smooth(t, 0.38, 0.54))
        sink_gap = opening * (1 - smooth(t, 0.42, 0.58))
        spark_gap = opening * (1 - smooth(t, 0.56, 0.74))
        panel_gap = opening * (1 - smooth(t, 0.68, 0.86))
        screw_gap = opening * (1 - smooth(t, 0.80, 0.95))
        front = -205 * panel_gap
        panel.shift((0, front, 0))
        filters.shift((0, front + 42 * fan_gap, 0))
        fans.shift((0, front + 88 * fan_gap, 0))
        mounts.shift((0, front - 38 * fan_gap, 0))
        for screw in screws:
            screw.shift((0, -205 * panel_gap - 62 * screw_gap, 0))
        for insert in inserts:
            insert.shift((0, -32 * panel_gap, 0))
        spark.shift((0, 258 * spark_gap, 0))
        pad.shift((0, 258 * spark_gap, 34 * sink_gap))
        heatsink.shift((0, 258 * spark_gap, 70 * sink_gap))
        stage.spin(build.wheels, stage.turns(t * 2))

    return Scene(130, pose, hold=26)


def parts_list():
    everything_apart = exploded()
    callouts = (
        Callout(1, (20, 120, 90), (0, -120)),
        Callout(2, (20, -204, 8), (-40, 90)),
        Callout(3, (43, -104, 96), (0, -110)),
        Callout(4, (30, -162, 17), (-60, 90)),
        Callout(5, (164, -246, 92), (20, -90)),
        Callout(6, (24, -29, 12.5), (-30, 90)),
        Callout(7, (148, -262, 12.5), (10, 90)),
        Callout(8, (26, 325, 98.5), (-90, 0)),
        Callout(9, (60, 375, 154), (-20, -90)),
        Callout(10, (11, 333, 36), (-70, 90)),
    )
    return Scene(1, lambda t: everything_apart.pose(0.3), callouts=callouts)


def inserts():
    build = Build()
    build.chassis()
    brass = build.inserts()
    iron = Group(parts.soldering_iron(build.materials))
    frame_view((86, 20, 56), 120, (-0.52, -1, 0.42), 560, (80, 0, 54))
    order = [1, 3, 2, 0]
    sites = [Vector((x, 2.75, z)) for x in parts.SCREW_X for z in parts.SCREW_Z]

    def pose(t):
        for turn, index in enumerate(order):
            start = turn * 0.235
            drop = smooth(t, start, start + 0.07)
            press = smooth(t, start + 0.11, start + 0.19)
            brass[index].visible(t >= start - 0.02)
            brass[index].shift((0, -34 * (1 - drop) - 5.0 * (1 - press), 0))
        turn = min(int(t / 0.235), 3)
        start = turn * 0.235
        here = sites[order[turn]]
        before = sites[order[turn - 1]] if turn else here
        travel = smooth(t, start - 0.005, start + 0.085)
        press = smooth(t, start + 0.11, start + 0.19)
        approach = smooth(t, start + 0.06, start + 0.11)
        leave = smooth(t, start + 0.20, start + 0.235) * 60 + smooth(t, 0.93, 1.0) * 260
        depth = -60 * (1 - approach) - 5.0 * (1 - press) - leave
        spot = before.lerp(here, travel)
        iron.shift((spot.x, here.y + depth, spot.z))

    return Scene(120, pose, hold=16)


def fans():
    build = Build()
    panel, filters, wheels, mounts = build.panel(), build.filters(), build.fans(), build.mounts()
    frame_view((86, 20, 56), 130, (0.62, 1, 0.50), 730, (86, 34, 46), floor=6.5)

    def pose(t):
        mounts.shift((0, -46 * (1 - smooth(t, 0.02, 0.26)), 0))
        filters.shift((0, 95 * (1 - smooth(t, 0.26, 0.48)), 0))
        filters.visible(t > 0.24)
        wheels.shift((0, 125 * (1 - smooth(t, 0.50, 0.76)), 0))
        wheels.visible(t > 0.48)
        stage.spin(build.wheels, stage.turns(3 * smooth(t, 0.74, 1.30)))
        panel.shift((0, 0, 0))

    return Scene(100, pose)


def heatsink():
    build = Build()
    build.spark()
    pad, sink = build.pad(), build.heatsink()
    frame_view((86, 115, 50), 120, (0.62, -1, 0.56), 680, (86, 112, 54), floor=13)

    def pose(t):
        pad.shift((0, 0, 62 * (1 - smooth(t, 0.04, 0.42))))
        sink.shift((0, 0, 95 * (1 - smooth(t, 0.46, 0.90))))
        sink.visible(t > 0.42)

    return Scene(60, pose)


def spark():
    build = Build()
    build.chassis()
    load = build.spark() + build.pad() + build.heatsink()
    frame_view((86, 190, 50), 190, (-0.62, 1, 0.62), 1010, (86, 205, 30))
    return Scene(64, lambda t: load.shift((0, 215 * (1 - smooth(t, 0.05, 0.95)), 0)))


def close():
    build = Build()
    build.chassis()
    build.spark()
    build.pad()
    build.heatsink()
    for insert in build.inserts():
        insert.shift((0, 0, 0))
    front = build.panel() + build.filters() + build.fans() + build.mounts() + build.leads()
    screws = build.screws()
    frame_view((86, 30, 50), 170, (-0.78, -1, 0.55), 850, (86, 30, 46))

    def pose(t):
        front.shift((0, -135 * (1 - smooth(t, 0.04, 0.50)), 0))
        for index, screw in enumerate(screws):
            begin = 0.52 + 0.07 * index
            travel = smooth(t, begin, begin + 0.22)
            screw.shift((0, -55 * (1 - travel), 0))
            screw.visible(t > 0.50)
        stage.spin(build.wheels, 0.3)

    return Scene(90, pose)


def wiring():
    build = Build()
    build.finished_case()
    m = build.materials
    path = [(13, 30, 80), (17, 42, 77), (18, 70, 75), (18, 190, 75), (16, 214, 62), (18, 232, 20), (26, 250, 5)]
    leads = [parts.fan_lead(side, path, m) for side in (-1, 1)]
    joints = [Group([parts.plug("joint", (x, 256, 5), (11, 15, 8), m["plug"])]) for x in (28, 144)]
    splitter = [
        parts.tube("splitter", [(28, 263, 5), (34, 280, 3), (64, 281, 3), (84, 288, 6), (86, 300, 8)], 1.8, m["cable"]),
        parts.tube("splitter", [(144, 263, 5), (138, 280, 3), (108, 281, 3), (88, 288, 6), (86, 300, 8)], 1.8, m["cable"]),
    ]
    dial = Group(parts.controller((86, 324, 0), m))
    supply = parts.tube("usb cable", [(86, 347, 8), (90, 368, 4), (128, 372, 3), (178, 350, 3), (186, 306, 3), (172, 274, 5)], 1.8, m["cable"])
    adapter = Group([
        parts.plug("usb-a plug", (169, 267, 5), (13, 16, 7), m["plug"]),
        parts.plug("usb-a adapter", (164, 251, 5), (15, 15, 8), m["steel"]),
    ])
    port_x = parts.SPARK_ORIGIN.x + parts.SPARK_SIZE.x - parts.USB_C_OFFSETS[1]
    port_y, port_z = parts.SPARK_ORIGIN.y + parts.SPARK_SIZE.y, parts.SPARK_ORIGIN.z + 14.0
    tail = parts.tube("adapter cable", [(161, 244, 5), (152, 232, 6), (port_x + 6, 226, 16), (port_x, 210, port_z)], 1.8, m["cable"])
    usb_c = Group([parts.plug("usb-c plug", (port_x, port_y + 9, port_z), (5.5, 20, 11), m["plug"])])
    frame_view((86, 230, 40), 210, (-0.50, 1, 0.92), 990, (100, 200, 30))

    def pose(t):
        stage.reveal(leads, 0.62 + 0.38 * smooth(t, 0.02, 0.18))
        for joint in joints:
            joint.visible(t > 0.17)
        stage.reveal(splitter, smooth(t, 0.18, 0.38))
        dial.shift((0, 110 * (1 - smooth(t, 0.26, 0.42)), 0))
        dial.visible(t > 0.25)
        stage.reveal([supply], smooth(t, 0.44, 0.66))
        adapter.visible(t > 0.65)
        stage.reveal([tail], smooth(t, 0.66, 0.84))
        usb_c.visible(t > 0.80)
        usb_c.shift((0, 26 * (1 - smooth(t, 0.80, 0.94)), 0))
        stage.glow([m["green led"], m["amber led"]], 1.5 if t > 0.93 else 0.0)
        stage.spin(build.wheels, stage.turns(smooth(t, 0.94, 1.4)))

    return Scene(110, pose, hold=36, accents=CONTROLLER_LIGHT_COLORS)


def airflow():
    build = Build()
    shell, panel = build.chassis(), build.panel()
    build.filters()
    build.fans()
    build.mounts()
    build.spark()
    build.pad()
    build.heatsink()
    for obj in shell.objects + panel.objects:
        stage.cut_away(obj, (-20, -20, 11.0), (13.0, 230, 103.9 if obj in shell.objects else 130))
    lanes = [(x, z, over) for x in (17, 33, 52) for z, over in ((28, False), (48, False), (74, True), (82, True))]
    lanes += [(x, z, over) for x in (86, 120) for z, over in ((74, True), (82, True))]
    per_lane, start, length = 5, -125.0, 460.0
    arrows = []
    seed = parts.air_arrow(build.materials)
    for lane_index, lane in enumerate(lanes):
        for slot in range(per_lane):
            arrow = seed.copy()
            bpy.context.scene.collection.objects.link(arrow)
            arrows.append((arrow, lane, (slot + 0.37 * lane_index) / per_lane))
    seed.hide_render = True
    frame_view((86, 90, 50), 190, (-1, -0.42, 0.42), 960, (70, 96, 44))

    def pose(t):
        stage.spin(build.wheels, stage.turns(6 / 7 * t))
        for arrow, (x, z, over), phase in arrows:
            progress = (phase + t / per_lane) % 1.0
            y = start + length * progress
            warm = smooth(y, 40, 200)
            edge = min(smooth(progress, 0.0, 0.10), 1 - smooth(progress, 0.90, 1.0))
            arrow.location = (x, y, z)
            arrow.color = (0.02 + 0.98 * warm, 0.30 - 0.10 * warm, 0.95 * (1 - warm) + 0.01, edge)

    return Scene(36, pose, hold=0)


def stacking():
    build = Build()
    first = build.finished_case()
    second = first.duplicate((0, 0, parts.STACK_PITCH))
    third = first.duplicate((0, 0, 2 * parts.STACK_PITCH))
    frame_view((86, 100, 150), 230, (-0.72, -1, 0.46), 1290, (86, 95, 172))

    def pose(t):
        second.shift((0, 0, 150 * (1 - smooth(t, 0.04, 0.46))))
        third.shift((0, 0, 190 * (1 - smooth(t, 0.50, 0.94))))
        third.visible(t > 0.44)
        stage.spin(build.wheels, 0.3)

    return Scene(80, pose)


SCENES = {scene.__name__: scene for scene in (hero, parts_list, exploded, inserts, fans, heatsink, spark, close, wiring, airflow, stacking)}
