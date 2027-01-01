import subprocess
import tempfile
from pathlib import Path

import numpy
from PIL import Image, ImageDraw, ImageFont

BACKDROP_EDGE = (13, 33, 64)
BACKDROP_GLOW = (40, 78, 130)
FRAMES_PER_SECOND = 20
GIF_WIDTH = 800
GIF_COLORS = 200
STILL_PIXEL_TOLERANCE = 3
GOLD = (242, 192, 75)
NAVY = (10, 22, 40)


def backdrop(width, height):
    rows, columns = numpy.mgrid[0:height, 0:width]
    distance = numpy.hypot(columns / width - 0.5, 0.9 * (rows / height - 0.5)) / 0.62
    fade = numpy.clip(distance, 0, 1)[..., None]
    fade = fade * fade * (3 - 2 * fade)
    pixels = numpy.array(BACKDROP_GLOW) * (1 - fade) + numpy.array(BACKDROP_EDGE) * fade
    return Image.fromarray(pixels.round().astype(numpy.uint8)).convert("RGBA")


def compose(path):
    rendered = Image.open(path).convert("RGBA")
    canvas = backdrop(*rendered.size)
    canvas.alpha_composite(rendered)
    return canvas.convert("RGB")


def annotate(image, marks):
    draw = ImageDraw.Draw(image)
    unit = image.width / 1200
    font = ImageFont.load_default(round(24 * unit))
    for number, (x, y), (dx, dy) in marks:
        cx, cy = x + dx * unit, y + dy * unit
        radius = 21 * unit
        draw.line((x, y, cx, cy), fill=GOLD, width=max(round(2.5 * unit), 1))
        draw.ellipse((x - 4.5 * unit, y - 4.5 * unit, x + 4.5 * unit, y + 4.5 * unit), fill=GOLD)
        draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=GOLD)
        draw.text((cx, cy), str(number), fill=NAVY, font=font, anchor="mm")
    return image


def frame_list(frames, hold, folder):
    listing = Path(folder) / "frames.txt"
    sequence = [*frames, *[frames[-1]] * hold]
    lines = [f"file '{frame.as_posix()}'\nduration {1 / FRAMES_PER_SECOND}" for frame in sequence]
    listing.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return listing


def encode(frames, hold, arguments, target, extra_input=()):
    with tempfile.TemporaryDirectory(prefix="vilya-encode-") as folder:
        source = ["-f", "concat", "-safe", "0", "-i", str(frame_list(frames, hold, folder)), *extra_input]
        subprocess.run(["ffmpeg", "-v", "error", "-y", *source, *arguments, str(target)], check=True)


def freeze_still_pixels(frames, folder):
    shown, frozen = None, []
    for index, frame in enumerate(frames):
        image = Image.open(frame)
        height = round(image.height * GIF_WIDTH / image.width / 2) * 2
        current = numpy.asarray(image.resize((GIF_WIDTH, height), Image.Resampling.LANCZOS)).astype(numpy.int16)
        if shown is None or index == len(frames) - 1:
            shown = current.copy()
        else:
            moved = numpy.abs(current - shown).max(axis=2) > STILL_PIXEL_TOLERANCE
            shown[moved] = current[moved]
        frozen.append(Path(folder) / f"frozen{index:04d}.png")
        Image.fromarray(shown.astype(numpy.uint8)).save(frozen[-1], compress_level=1)
    return frozen


def build_palette(frames, hold, accents, target):
    encode(frames, hold, ["-vf", f"fps={FRAMES_PER_SECOND},palettegen=max_colors={GIF_COLORS}:stats_mode=full", "-frames:v", "1", "-update", "1"], target)
    palette = numpy.array(Image.open(target).convert("RGBA"))
    slots = palette.reshape(-1, 4)
    for slot, color in enumerate(accents, start=GIF_COLORS):
        slots[slot] = (*color, 255)
    Image.fromarray(palette).save(target)


def write_gif(frames, hold, target, accents=()):
    graph = f"[0:v]fps={FRAMES_PER_SECOND}[a];[a][1:v]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle"
    with tempfile.TemporaryDirectory(prefix="vilya-gif-") as folder:
        frozen = freeze_still_pixels(frames, folder)
        palette = Path(folder) / "palette.png"
        build_palette(frozen, hold, accents, palette)
        encode(frozen, hold, ["-filter_complex", graph, "-loop", "0"], target, ["-i", str(palette)])
