"""F3 Lange Captions: fitting logic. Scenario IDs refer to docs/tickets/F3.md."""

import pytest

from f3_texts import TEXT_150, WORD_60
from meme_generator.fitting import (
    CaptionTooLong,
    fit_caption,
    initial_font_size,
    max_block_height,
    max_line_width,
    min_font_size,
)


def test_fixtures_have_the_lengths_from_the_issue() -> None:
    assert len(TEXT_150) == 150
    assert len(WORD_60) == 60 and " " not in WORD_60


def test_s1_short_text_starts_at_a_tenth_of_the_height() -> None:
    fit = fit_caption("hello", 800, 600)
    assert fit.font_size == 60
    assert fit.lines == ("HELLO",)


def test_s2_wraps_at_word_boundaries_within_90_percent() -> None:
    text = "one does not simply walk into mordor"
    fit = fit_caption(text, 800, 600)
    assert len(fit.lines) == 2
    assert fit.font_size == initial_font_size(600)
    assert " ".join(fit.lines) == text.upper()
    assert fit.width <= max_line_width(800)


def test_s3_shrinks_until_block_fits_a_quarter_and_takes_largest_size() -> None:
    text = "this text is long enough to need several lines on a small image"
    fit = fit_caption(text, 400, 400)
    assert fit.font_size < initial_font_size(400)
    assert fit.height <= max_block_height(400)
    # one px larger would not fit: either too high or a word too wide
    assert fit.font_size == _largest_fitting_size(text, 400, 400)


def _largest_fitting_size(text: str, w: int, h: int) -> int:
    from meme_generator import fitting

    for size in range(initial_font_size(h), min_font_size(h) - 1, -1):

        def fits(line: str, size: int = size) -> bool:
            left, _, right, _ = fitting.line_box(line, size)
            return right - left <= max_line_width(w)

        lines = fitting.wrap(text.upper().split(), fits)
        if lines is not None:
            _, top, _, bottom = fitting.block_box(lines, size)
            if bottom - top <= max_block_height(h):
                return size
    raise AssertionError("does not fit")


@pytest.mark.parametrize(("height", "minimum"), [(300, 14), (1500, 50)])
def test_s4_lower_limit(height: int, minimum: int) -> None:
    assert min_font_size(height) == minimum


def test_s5_too_long_raises() -> None:
    with pytest.raises(CaptionTooLong):
        fit_caption("word " * 200, 400, 400)


def test_s7_long_word_shrinks_into_one_line_on_large_image() -> None:
    fit = fit_caption(WORD_60, 1200, 800)
    assert fit.lines == (WORD_60,)
    assert fit.font_size < initial_font_size(800)
    assert fit.width <= max_line_width(1200)


def test_s8_long_word_on_400_square_does_not_fit_and_is_not_split() -> None:
    with pytest.raises(CaptionTooLong):
        fit_caption(WORD_60, 400, 400)


def test_s9_150_chars_on_400_square_fit() -> None:
    fit = fit_caption(TEXT_150, 400, 400)
    assert fit.height <= 100
    assert fit.width <= 360
    assert fit.font_size >= 14
    assert " ".join(fit.lines) == " ".join(TEXT_150.upper().split())


def test_s10_top_and_bottom_are_independent() -> None:
    long_fit = fit_caption(TEXT_150, 400, 400)
    short_fit = fit_caption("ok", 400, 400)
    assert long_fit.font_size < short_fit.font_size == initial_font_size(400)
