"""The meme page in a real browser (pytest-playwright)."""

from pathlib import Path

from playwright.sync_api import Page, expect


def test_jpeg_with_top_text_shows_meme(page: Page, jpeg_path: Path) -> None:
    page.goto("/")
    page.get_by_label("Image").set_input_files(jpeg_path)
    page.get_by_label("Top text").fill("hello")
    page.get_by_role("button", name="Create meme").click()

    meme = page.get_by_role("img", name="Meme")
    expect(meme).to_be_visible()
    expect(meme).to_have_js_property("naturalWidth", 800)


def test_s11_too_long_caption_shows_message(page: Page, jpeg_path: Path) -> None:
    page.goto("/")
    page.get_by_label("Image").set_input_files(jpeg_path)
    page.get_by_label("Top text").fill("A" * 120)
    page.get_by_role("button", name="Create meme").click()

    alert = page.get_by_role("alert")
    expect(alert).to_be_visible()
    expect(alert).to_contain_text("422")
    expect(alert).to_contain_text("Top text is too long")
    expect(page.get_by_role("img", name="Meme")).to_be_hidden()


def test_s9_long_caption_shows_meme(page: Page, jpeg_path: Path) -> None:
    page.goto("/")
    page.get_by_label("Image").set_input_files(jpeg_path)
    page.get_by_label("Top text").fill(
        "Wenn der Kaffee am Montagmorgen leer ist und das Meeting schon begonnen hat, "
        "hilft nur noch ein tiefer Seufzer"
    )
    page.get_by_label("Bottom text").fill("und ein langer Blick aus dem Fenster")
    page.get_by_role("button", name="Create meme").click()

    expect(page.get_by_role("img", name="Meme")).to_be_visible()
    expect(page.get_by_role("alert")).to_be_hidden()
