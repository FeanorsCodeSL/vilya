import argparse
import sys
import tempfile
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))

import stage
from encode import annotate, compose, write_gif, write_mp4
from scenes import SCENES

MEDIA = Path(__file__).resolve().parent.parent / "media"


def render_frame(path):
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    return path


def on_screen(callouts):
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    marks = []
    for callout in callouts:
        view = world_to_camera_view(scene, scene.camera, Vector(callout.anchor))
        position = (view.x * scene.render.resolution_x, (1 - view.y) * scene.render.resolution_y)
        marks.append((callout.number, position, callout.offset))
    return marks


def render_scene(name, output, size, samples, only):
    stage.reset()
    stage.setup_render(*size, samples)
    scene = SCENES[name]()
    with tempfile.TemporaryDirectory(prefix=f"vilya-{name}-") as folder:
        if only or scene.frames == 1:
            for moment in only or [0.0]:
                scene.pose(moment)
                suffix = f"-{round(moment * 100):03d}" if only else ""
                image = compose(render_frame(Path(folder) / "still.png"))
                annotate(image, on_screen(scene.callouts)).save(output / f"{name}{suffix}.png", optimize=True)
            return
        last = scene.frames if scene.hold == 0 else scene.frames - 1
        frames = []
        for index in range(scene.frames):
            scene.pose(index / last)
            path = render_frame(Path(folder) / f"raw{index:04d}.png")
            frames.append(Path(folder) / f"{index:04d}.png")
            compose(path).save(frames[-1])
        write_gif(frames, scene.hold, output / f"{name}.gif", scene.accents)
        write_mp4(frames, scene.hold, output / f"{name}.mp4")


def main():
    parser = argparse.ArgumentParser(description="Render the Vilya images and animations.")
    parser.add_argument("scenes", nargs="*", default=list(SCENES), help=f"any of: {', '.join(SCENES)}")
    parser.add_argument("--output", type=Path, default=MEDIA)
    parser.add_argument("--size", type=int, nargs=2, default=(1200, 800), metavar=("WIDTH", "HEIGHT"))
    parser.add_argument("--samples", type=int, default=96)
    parser.add_argument("--at", type=float, nargs="+", help="render stills at these moments (0 to 1) instead of an animation")
    arguments = parser.parse_args()
    unknown = [name for name in arguments.scenes if name not in SCENES]
    if unknown:
        parser.error(f"unknown scene: {', '.join(unknown)}")
    output = arguments.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    for name in arguments.scenes:
        render_scene(name, output, arguments.size, arguments.samples, arguments.at)


if __name__ == "__main__":
    main()
