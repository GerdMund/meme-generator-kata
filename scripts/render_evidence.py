"""Render F3 evidence images to docs/tickets/F3/.

Usage: uv run python scripts/render_evidence.py [seed]
"""

import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from meme_generator.fitting import max_block_height, max_line_width
from meme_generator.rendering import CaptionPartTooLong, render_caption

OUT = Path(__file__).resolve().parents[1] / "docs" / "tickets" / "F3"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
from f3_texts import TEXT_150, WORD_60  # noqa: E402
from test_fitting_random import random_text  # noqa: E402


def background(w: int, h: int) -> Image.Image:
    image = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(image)
    for y in range(h):
        draw.line([(0, y), (w, y)], fill=(40 + 120 * y // h, 90, 160 - 80 * y // h))
    return image


def guides(image: Image.Image) -> Image.Image:
    """Red guides: 90 % width, and per block a band of 1/4 height starting at the margin."""
    w, h = image.size
    out = image.copy()
    draw = ImageDraw.Draw(out)
    side = (w - max_line_width(w)) / 2
    for x in (side, w - side):
        draw.line([(x, 0), (x, h)], fill="red")
    margin = max(4, h // 40)
    for y in (margin, margin + max_block_height(h), h - margin - max_block_height(h), h - margin):
        draw.line([(0, y), (w, y)], fill="red")
    return out


def render(name: str, size: tuple[int, int], top: str | None, bottom: str | None) -> str:
    try:
        meme = render_caption(background(*size), top, bottom)
    except CaptionPartTooLong as error:
        return f"| {name} | {size[0]}×{size[1]} | 422: {error.part} too long |"
    meme.save(OUT / f"{name}.jpg", quality=90)
    guides(meme).save(OUT / f"{name}-hilfslinien.png")
    return f"| {name} | {size[0]}×{size[1]} | ![{name}]({name}-hilfslinien.png) |"


def main() -> None:
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else random.SystemRandom().randrange(1_000_000)
    OUT.mkdir(parents=True, exist_ok=True)
    rows = [
        render("s1-kurz", (800, 600), "hello", None),
        render("s9-150-zeichen-400x400", (400, 400), TEXT_150, None),
        render("s8-wort-60-zeichen-400x400", (400, 400), WORD_60, None),
        render("s7-wort-60-zeichen-1200x800", (1200, 800), WORD_60, None),
        render("s10-lang-oben-kurz-unten", (400, 400), TEXT_150, "ok"),
    ]
    rng = random.Random(seed)
    sizes = [(400, 400), (800, 600), (600, 900), (1200, 800)]
    for i in range(6):
        rows.append(
            render(f"zufall-{seed}-{i}", rng.choice(sizes), random_text(rng), random_text(rng))
        )
    header = "| Fall | Bild | Ergebnis (rote Linien: 90 % Breite, je Block 1/4 Höhe ab Rand) |"
    index = [header, "| -- | -- | -- |"]
    (OUT / "README.md").write_text(
        f"# F3 Nachweise\n\nZufalls-Seed: {seed}\n\n" + "\n".join(index + rows) + "\n",
        encoding="utf-8",
    )
    print(f"seed={seed}")


if __name__ == "__main__":
    main()
