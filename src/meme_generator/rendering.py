"""Rendering: draw the Caption on one frame."""

from PIL import Image, ImageDraw

from meme_generator.fitting import (
    CaptionTooLong,
    Fit,
    block_box,
    fit_caption,
    font,
    initial_font_size,
    line_pitch,
)

FILL = "white"
OUTLINE = "black"


class CaptionPartTooLong(CaptionTooLong):
    """Says which part of the Caption does not fit: "Top text" or "Bottom text"."""

    def __init__(self, part: str) -> None:
        super().__init__(part)
        self.part = part


def load_font() -> None:
    """Fail at startup, not on the first request, if the font is missing."""
    font(initial_font_size(1000))


def _fit(text: str | None, size: tuple[int, int], part: str) -> Fit | None:
    if not text or not text.strip():
        return None
    try:
        return fit_caption(text, *size)
    except CaptionTooLong as error:
        raise CaptionPartTooLong(part) from error


def render_caption(
    frame: Image.Image, top_text: str | None, bottom_text: str | None
) -> Image.Image:
    """Return a copy of `frame` with the Caption drawn in Meme style.

    Raises `CaptionPartTooLong` if Top text or Bottom text does not fit (F3).
    """
    width, height = frame.size
    top = _fit(top_text, frame.size, "Top text")
    bottom = _fit(bottom_text, frame.size, "Bottom text")
    meme = frame.copy()
    draw = ImageDraw.Draw(meme)
    margin = max(4, height // 40)

    def write(fit: Fit, block_top: float) -> None:
        _, ink_top, _, _ = block_box(fit.lines, fit.font_size)
        for i, line in enumerate(fit.lines):
            draw.text(
                (width / 2, block_top - ink_top + i * line_pitch(fit.font_size)),
                line,
                anchor="ms",
                font=font(fit.font_size),
                fill=FILL,
                stroke_width=fit.stroke,
                stroke_fill=OUTLINE,
            )

    if top:
        write(top, margin)
    if bottom:
        write(bottom, height - margin - bottom.height)
    return meme
