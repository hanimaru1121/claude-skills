#!/usr/bin/env python3
"""Take review screenshots of a landing page (desktop + mobile, first view + full page).

Usage: python3 shoot.py <html-file-or-url> <out-dir>

Uses Playwright if it is installed (with the locally installed Google Chrome when found,
so `playwright install` is not required). Falls back to headless Google Chrome, which can
only capture a fixed-height window (the full-page shots are then a tall window instead).
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

SHOTS = [
    # name, width, height, full_page, device_scale
    ("desktop-first", 1440, 900, False, 1),
    ("desktop-full", 1440, 900, True, 1),
    ("mobile-first", 390, 844, False, 2),
    ("mobile-full", 390, 844, True, 2),
]

CHROME_CANDIDATES = [
    os.environ.get("LPB48_CHROME", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome") or "",
    shutil.which("google-chrome-stable") or "",
    shutil.which("chromium") or "",
    shutil.which("chromium-browser") or "",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


def find_chrome():
    for c in CHROME_CANDIDATES:
        if c and Path(c).exists():
            return c
    return None


def to_url(target):
    if target.startswith(("http://", "https://", "file://")):
        return target
    return Path(target).resolve().as_uri()


def with_playwright(url, out):
    from playwright.sync_api import sync_playwright  # noqa: import inside on purpose

    chrome = find_chrome()
    with sync_playwright() as p:
        kwargs = {"executable_path": chrome} if chrome else {}
        browser = p.chromium.launch(**kwargs)
        for name, w, h, full, scale in SHOTS:
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
            page.goto(url, wait_until="load")
            page.wait_for_timeout(1500)
            if full and scale > 1:
                # Chrome cannot capture images taller than ~16,000 device pixels; long pages
                # at 2x come back with repeated slices. Fall back to 1x for those.
                height = page.evaluate("document.documentElement.scrollHeight")
                if height * scale > 15000:
                    page.close()
                    page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
                    page.goto(url, wait_until="load")
                    page.wait_for_timeout(1500)
            if full:
                page.evaluate("for (const i of document.images) { i.loading = 'eager'; }")
                # scroll through the page so lazy images and scroll-triggered reveals fire
                page.evaluate("""async () => {
                    for (let y = 0; y < document.body.scrollHeight; y += innerHeight / 2) {
                        scrollTo(0, y); await new Promise(r => setTimeout(r, 120));
                    }
                }""")
                page.wait_for_timeout(800)
                page.evaluate("window.scrollTo(0, 0)")
                page.wait_for_timeout(400)
            page.screenshot(path=str(out / f"{name}.png"), full_page=full)
            page.close()
        browser.close()


def with_chrome(url, out):
    chrome = find_chrome()
    if not chrome:
        sys.exit("No Playwright and no Google Chrome found. Install one of them, or review with a browser tool.")
    for name, w, h, full, _scale in SHOTS:
        height = 6000 if full else h
        subprocess.run(
            [chrome, "--headless=new", "--hide-scrollbars", "--disable-gpu",
             f"--window-size={w},{height}", "--virtual-time-budget=2500",
             f"--screenshot={out / (name + '.png')}", url],
            check=True, capture_output=True,
        )


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    url, out = to_url(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    try:
        import playwright  # noqa: F401
        with_playwright(url, out)
        engine = "playwright"
    except ImportError:
        with_chrome(url, out)
        engine = "chrome-headless (full-page shots are a 6000px-tall window)"
    for name, *_ in SHOTS:
        print(out / f"{name}.png")
    print(f"engine: {engine}")


if __name__ == "__main__":
    main()
