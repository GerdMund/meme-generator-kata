"""F3 S6 with random texts. Seed: env F3_SEED or random, shown on failure."""

import os
import random
import string

from PIL import Image

from meme_generator.fitting import (
    CaptionTooLong,
    fit_caption,
    max_block_height,
    max_line_width,
    min_font_size,
)
from meme_generator.rendering import CaptionPartTooLong, render_caption

SEED = int(os.environ.get("F3_SEED", random.SystemRandom().randrange(1_000_000)))
SIZES = [(400, 400), (800, 600), (600, 900), (1200, 800), (300, 200)]


def random_text(rng: random.Random) -> str:
    alphabet = string.ascii_letters + "ÄÖÜäöüß0123456789!?.,-"
    words = [
        "".join(rng.choice(alphabet) for _ in range(rng.choice([1, 2, 3, 5, 8, 12, 20, 35])))
        for _ in range(rng.randint(1, 30))
    ]
    return " ".join(words)


def test_s6_random_texts_fit_or_are_rejected_never_cut() -> None:
    rng = random.Random(SEED)
    for case in range(100):
        text = random_text(rng)
        w, h = rng.choice(SIZES)
        context = f"seed={SEED} case={case} size={w}x{h} text={text!r}"
        try:
            fit = fit_caption(text, w, h)
        except CaptionTooLong:
            continue
        assert fit.width <= max_line_width(w), context
        assert fit.height <= max_block_height(h), context
        assert fit.font_size >= min_font_size(h), context
        assert " ".join(fit.lines) == " ".join(text.upper().split()), context


def test_s6_random_rendered_blocks_are_complete_and_inside_bounds() -> None:
    """Top and Bottom, random texts: every line drawn in full, inside 90 % and its quarter."""
    from test_rendering import assert_block_drawn_completely

    rng = random.Random(SEED + 1)
    checked = 0
    while checked < 25:
        top_text, bottom_text = random_text(rng), random_text(rng)
        w, h = rng.choice(SIZES)
        source = Image.new("RGB", (w, h), (60, 120, 160))
        try:
            meme = render_caption(source, top_text, bottom_text)
        except CaptionPartTooLong:
            continue
        margin = max(4, h // 40)
        context = f"seed={SEED + 1} size={w}x{h} top={top_text!r} bottom={bottom_text!r}"
        top_fit, bottom_fit = fit_caption(top_text, w, h), fit_caption(bottom_text, w, h)
        left, top, right, _ = assert_block_drawn_completely(
            source, meme, top_fit, (0, h // 2), context, count_lines=False
        )
        assert right - left <= max_line_width(w) + 1 and abs(top - margin) <= 2, context
        left, _, right, bottom = assert_block_drawn_completely(
            source, meme, bottom_fit, (h // 2, h), context, count_lines=False
        )
        assert right - left <= max_line_width(w) + 1 and abs(bottom - (h - margin)) <= 2, context
        checked += 1
