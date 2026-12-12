"""Drawing primitives for the interactive preview and deterministic exports."""

from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

INK = "#172e3b"
MUTED = "#4b6172"
PAPER = "#f0f4f6"
WHITE = "#ffffff"
TEAL = "#007b6a"
BLUE = "#2252b3"
LINE = "#d1dfe7"
MINT = "#cdf6e8"
ORANGE = "#a45806"


@lru_cache(maxsize=48)
def font(size, bold=False):
    candidates = (
        ("segoeuib.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf")
        if bold
        else ("segoeui.ttf", "DejaVuSans.ttf", "Arial.ttf")
    )
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def text(d, x, y, value, size=18, color=INK, bold=False, anchor="lt"):
    d.text((x, y), str(value), font=font(size, bold), fill=color, anchor=anchor)


def box(d, rect, color=WHITE, radius=16, edge=None):
    d.rounded_rectangle(rect, radius, fill=color, outline=edge, width=2)


def frame(title, section, status, active=True):
    image = Image.new("RGB", (1120, 700), PAPER)
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, 1120, 80), fill=INK)
    d.ellipse((32, 28, 56, 52), fill="#4be0bd")
    d.ellipse((40, 36, 48, 44), fill=INK)
    text(d, 70, 39, title, 27, WHITE, True, "lm")
    text(d, 318, 40, section, 19, "#c2d4e3", False, "lm")
    box(d, (816, 17, 1090, 63), MINT if active else "#ffedca", 23)
    text(d, 953, 40, status, 18, TEAL if active else ORANGE, True, "mm")
    return image, d


def cursor(d, x, y, pressed=False):
    fill = "#ffcb6e" if pressed else "#28e2ba"
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=fill, outline=INK, width=3)
    d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=INK)


def save_media(frames, directory, cover):
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    frames[cover].save(path / "tela.png")
    reduced = [img.resize((840, 525), Image.Resampling.LANCZOS) for img in frames]
    reduced[0].save(
        path / "demo.gif",
        save_all=True,
        append_images=reduced[1:],
        duration=750,
        loop=0,
        optimize=True,
    )
