"""Caption fitting: font size, outline width, line breaks (F3).

A text is fitted on its own (Top text and Bottom text independently):
start at 1/10 of the image height, wrap at word boundaries to 90 % of the image width,
shrink while the block is taller than 1/4 of the image or a single word is wider than a line.
Below the minimum size the text does not fit: `CaptionTooLong`. Text is never cut.
"""

from collections.abc import Callable
from dataclasses import dataclass
from functools import cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT_PATH = Path(__file__).resolve().parents[2] / "assets" / "fonts" / "Anton-Regular.ttf"
LINE_WIDTH_RATIO = 0.9
BLOCK_HEIGHT_RATIO = 0.25
LINE_PITCH_RATIO = 1.1


class CaptionTooLong(ValueError):
    """The text does not fit even at the minimum font size."""


@dataclass(frozen=True)
class Fit:
    font_size: int
    stroke: int
    lines: tuple[str, ...]
    width: int
    """Widest line in px, outline included."""
    height: int
    """Ink height of the whole block in px, outline included."""


@cache
def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_PATH, size)


_MEASURE = ImageDraw.Draw(Image.new("L", (1, 1)))


def initial_font_size(image_height: int) -> int:
    return max(14, image_height // 10)


def min_font_size(image_height: int) -> int:
    return max(14, image_height // 30)


def stroke_width(font_size: int) -> int:
    return max(1, font_size // 15)


def line_pitch(font_size: int) -> int:
    return round(font_size * LINE_PITCH_RATIO)


def max_line_width(image_width: int) -> float:
    return image_width * LINE_WIDTH_RATIO


def max_block_height(image_height: int) -> float:
    return image_height * BLOCK_HEIGHT_RATIO


def line_box(line: str, font_size: int, baseline: float = 0) -> tuple[float, float, float, float]:
    """Ink box of one line drawn centered at x=0 on `baseline` (anchor "ms"), outline included."""
    return _MEASURE.textbbox(
        (0, baseline), line, font=font(font_size), anchor="ms", stroke_width=stroke_width(font_size)
    )


def block_box(lines: tuple[str, ...], font_size: int) -> tuple[float, float, float, float]:
    """Ink box of all lines, first baseline at y=0, outline included."""
    boxes = [line_box(line, font_size, i * line_pitch(font_size)) for i, line in enumerate(lines)]
    return (
        min(b[0] for b in boxes),
        min(b[1] for b in boxes),
        max(b[2] for b in boxes),
        max(b[3] for b in boxes),
    )


def wrap(words: list[str], fits: Callable[[str], bool]) -> tuple[str, ...] | None:
    """Greedy wrap at word boundaries. None if a single word does not fit on a line."""
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}" if current else word
        if fits(candidate):
            current = candidate
        elif not current or not fits(word):
            return None
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return tuple(lines)


def fit_caption(text: str, image_width: int, image_height: int) -> Fit:
    """Largest layout of `text` (upper-cased) that fits; raises `CaptionTooLong` otherwise."""
    words = text.upper().split()
    if not words:
        raise ValueError("empty caption")
    limit_w = max_line_width(image_width)
    limit_h = max_block_height(image_height)
    for size in range(initial_font_size(image_height), min_font_size(image_height) - 1, -1):

        def fits(line: str, size: int = size) -> bool:
            left, _, right, _ = line_box(line, size)
            return right - left <= limit_w

        lines = wrap(words, fits)
        if lines is None:
            continue
        left, top, right, bottom = block_box(lines, size)
        if bottom - top <= limit_h:
            return Fit(size, stroke_width(size), lines, round(right - left), round(bottom - top))
    raise CaptionTooLong(text)
