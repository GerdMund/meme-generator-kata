"""Screenshots of the page for F3 evidence (S9, S11).

Usage: uv run python scripts/render_page_screenshots.py .
"""

import subprocess
import sys
import time
from pathlib import Path

import httpx
from playwright.sync_api import sync_playwright

repo = Path(sys.argv[1])
out = repo / "docs/tickets/F3"
srv = subprocess.Popen(
    [sys.executable, "-m", "uvicorn", "meme_generator.app:app", "--port", "8765"], cwd=repo
)
try:
    for _ in range(100):
        try:
            if httpx.get("http://127.0.0.1:8765/health").status_code == 200:
                break
        except httpx.TransportError:
            time.sleep(0.1)
    img = repo / "e2e/fixtures/gradient-800x600.jpg"
    cases = {
        "seite-s9-langer-text": (
            "Wenn der Kaffee am Montagmorgen leer ist und das Meeting schon begonnen hat, "
            "hilft nur noch ein tiefer Seufzer",
            "und ein langer Blick aus dem Fenster",
        ),
        "seite-s11-zu-lang-422": ("A" * 120, ""),
    }
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", slow_mo=400)
        for name, (top, bottom) in cases.items():
            ctx = b.new_context(viewport={"width": 800, "height": 1000})
            page = ctx.new_page()
            page.goto("http://127.0.0.1:8765/")
            page.get_by_label("Image").set_input_files(img)
            page.get_by_label("Top text").fill(top)
            if bottom:
                page.get_by_label("Bottom text").fill(bottom)
            page.get_by_role("button", name="Create meme").click()
            page.wait_for_timeout(2500)
            page.screenshot(path=str(out / f"{name}.png"))
            ctx.close()
        b.close()
finally:
    srv.terminate()
