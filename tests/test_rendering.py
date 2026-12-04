from PIL import Image, ImageChops

from meme_generator.fitting import Fit, fit_caption, initial_font_size, line_box
from meme_generator.rendering import render_caption


def changed_rows(before: Image.Image, after: Image.Image) -> tuple[int, int]:
    bbox = ImageChops.difference(before, after).getbbox()
    assert bbox is not None
    return bbox[1], bbox[3]


def test_top_text_only_changes_top_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, "hello", None))
    assert top < 20
    assert bottom < source.height // 4 + 10


def test_bottom_text_only_changes_bottom_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, None, "hello"))
    assert top > source.height * 3 // 4 - 10
    assert bottom > source.height - 20


def test_render_does_not_modify_source() -> None:
    source = Image.new("RGB", (200, 100), "black")
    render_caption(source, "x", None)
    assert source.getbbox() is None or source.getextrema() == ((0, 0), (0, 0), (0, 0))


def test_s9_150_chars_rendered_stay_within_90_percent_and_top_quarter() -> None:
    from f3_texts import TEXT_150

    source = Image.new("RGB", (400, 400), (60, 120, 160))
    meme = render_caption(source, TEXT_150, None)
    box = ImageChops.difference(source, meme).getbbox()
    assert box is not None
    left, _, right, bottom = box
    assert right - left <= 360
    assert left >= 400 * 0.05 - 1 and right <= 400 * 0.95 + 1
    assert bottom <= 400 // 4 + max(4, 400 // 40)


def test_s10_long_top_and_short_bottom_do_not_overlap() -> None:
    from f3_texts import TEXT_150

    source = Image.new("RGB", (400, 400), (60, 120, 160))
    meme = render_caption(source, TEXT_150, "ok")
    diff = ImageChops.difference(source, meme)
    middle = diff.crop((0, 400 // 4 + 15, 400, 400 * 3 // 4 - 15)).getbbox()
    assert middle is None


def _ink(
    source: Image.Image, meme: Image.Image, top: int, bottom: int
) -> tuple[int, int, int, int]:
    """Ink box (absolute coordinates) of what changed between `top` and `bottom` rows."""
    box = ImageChops.difference(source, meme).crop((0, top, source.width, bottom)).getbbox()
    assert box is not None, "no ink in band"
    return box[0], box[1] + top, box[2], box[3] + top


def assert_block_drawn_completely(
    source: Image.Image,
    meme: Image.Image,
    fit: Fit,
    band: tuple[int, int],
    context: str = "",
    count_lines: bool = True,
) -> tuple[int, int, int, int]:
    """The ink of a block has the size the fit promised: no line lost, cut or stacked (F3 S6).

    `count_lines` also checks line by line (number of lines, width of each line), so a missing
    or shortened word in any line is caught. Only reliable for texts without umlauts and
    descenders, where neighbouring lines do not touch.
    """
    left, top, right, bottom = _ink(source, meme, *band)
    # Drawn ink may be a few px narrower than the measured box (anti-aliasing, side bearings).
    # A lost, shortened or stacked line differs by far more than this tolerance.
    tolerance = max(4, fit.font_size // 10)
    assert abs((right - left) - fit.width) <= tolerance, (
        f"width {right - left} != {fit.width} {context}"
    )
    assert abs((bottom - top) - fit.height) <= tolerance, (
        f"height {bottom - top} != {fit.height} {context}"
    )
    if not count_lines:
        return left, top, right, bottom
    diff = ImageChops.difference(source, meme).crop((0, top, source.width, bottom)).convert("L")
    inked = [diff.crop((0, y, diff.width, y + 1)).getbbox() is not None for y in range(diff.height)]
    starts = [i for i, ink in enumerate(inked) if ink and (i == 0 or not inked[i - 1])]
    ends = [
        i + 1 for i, ink in enumerate(inked) if ink and (i + 1 == len(inked) or not inked[i + 1])
    ]
    assert len(starts) == len(fit.lines), f"{len(starts)} ink bands for {len(fit.lines)} lines"
    for line, start, end in zip(fit.lines, starts, ends, strict=True):
        line_ink = diff.crop((0, start, diff.width, end)).getbbox()
        assert line_ink is not None
        l_left, _, l_right, _ = line_box(line, fit.font_size)
        assert abs((line_ink[2] - line_ink[0]) - (l_right - l_left)) <= tolerance, (
            f"line {line!r}: ink {line_ink[2] - line_ink[0]} != {l_right - l_left} {context}"
        )
    return left, top, right, bottom


def test_s6_s9_all_lines_drawn_in_full_top_and_bottom() -> None:
    """Catches lines that are dropped, shortened, stacked or pushed out of the image."""
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    top_text = "ONE DOES NOT SIMPLY WALK INTO MORDOR WITHOUT A PLAN AND A SNACK"
    bottom_text = "BRACE YOURSELVES THE MEETING IS COMING"
    meme = render_caption(source, top_text, bottom_text)
    margin = max(4, 400 // 40)
    top_fit, bottom_fit = fit_caption(top_text, 400, 400), fit_caption(bottom_text, 400, 400)
    assert len(top_fit.lines) >= 2 and len(bottom_fit.lines) >= 2
    _, t_top, _, _ = assert_block_drawn_completely(source, meme, top_fit, (0, 200))
    _, _, _, b_bottom = assert_block_drawn_completely(source, meme, bottom_fit, (200, 400))
    assert abs(t_top - margin) <= 2
    assert abs(b_bottom - (400 - margin)) <= 2


def test_s10_short_bottom_keeps_full_size_when_top_is_long_rendered() -> None:
    """Top and Bottom are fitted independently in render_caption, not with a shared size."""
    from f3_texts import TEXT_150

    source = Image.new("RGB", (400, 400), (60, 120, 160))
    meme = render_caption(source, TEXT_150, "OK")
    alone = render_caption(source, None, "OK")
    assert (
        ImageChops.difference(
            meme.crop((0, 200, 400, 400)), alone.crop((0, 200, 400, 400))
        ).getbbox()
        is None
    )
    assert fit_caption("OK", 400, 400).font_size == initial_font_size(400)
    assert fit_caption(TEXT_150, 400, 400).font_size < initial_font_size(400)
