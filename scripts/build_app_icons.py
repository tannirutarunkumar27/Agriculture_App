"""Draw the Crop Advisor app icon ("Terrace light": a seedling rising from terraced fields under a low marigold sun) and write
app/web/icons/icon.svg plus the PNGs the manifest and iOS use. Palette: "Paddy & Marigold" (see app/web/style.css).

    pip install playwright          # the PNGs are rasterised by headless Chromium; no browser download is needed if one is installed
    python scripts/build_app_icons.py [--chromium /path/to/chrome]

icon.svg and icon-192/512.png are the "any" icons (rounded square, transparent corners); icon-maskable-512.png is full-bleed with the
artwork kept inside the central 80 % safe zone, as Android's adaptive-icon masks require.
"""
from __future__ import annotations

import argparse
from pathlib import Path

ICONS = Path(__file__).resolve().parents[1] / "app" / "web" / "icons"
FERN, FERN_DEEP, MARIGOLD, TERRACOTTA, CREAM = "#1f5a3a", "#143f29", "#f9a620", "#c4502f", "#fbfaf0"


def art(maskable: bool) -> str:
    """The 512x512 drawing. In the maskable version the sun and seedling shrink into the safe zone and the terraces run full-bleed."""
    k = 0.8 if maskable else 1.0
    fg = f'<g transform="translate(256 256) scale({k}) translate(-256 -256)">'
    sun = f'<circle cx="382" cy="128" r="58" fill="{MARIGOLD}"/>'
    sprout = (f'<g transform="translate(-44 -6)" fill="{CREAM}" stroke="{CREAM}" stroke-width="22" stroke-linecap="round" stroke-linejoin="round">'
              '<path d="M256 420V190" fill="none"/><path d="M256 300c-52 0-84-34-92-82 52 0 88 30 92 82z"/>'
              '<path d="M256 250c52 0 84-34 92-82-52 0-88 30-92 82z"/><path d="M256 190c-30-20-34-54-18-86 30 18 40 52 18 86z"/></g>')
    bands = (f'<path d="M-4 392Q256 346 516 392V516H-4z" fill="{MARIGOLD}"/><path d="M-4 432Q256 388 516 432V516H-4z" fill="{TERRACOTTA}"/>'
             f'<path d="M-4 470Q256 440 516 470V516H-4z" fill="{FERN_DEEP}"/>')
    return f'{fg}{sun}{sprout}</g>{bands}'


def svg(maskable: bool = False) -> str:
    bg = f'<rect width="512" height="512" fill="{FERN}"/>' if maskable else f'<rect width="512" height="512" rx="112" fill="{FERN}"/>'
    clip = "" if maskable else '<clipPath id="r"><rect width="512" height="512" rx="112"/></clipPath>'
    body = art(maskable)
    body = body if maskable else f'<g clip-path="url(#r)">{body}</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><defs>{clip}</defs>{bg}{body}</svg>'


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chromium", default=None, help="path to a Chrome/Chromium binary (default: Playwright's own)")
    a = ap.parse_args()
    (ICONS / "icon.svg").write_text(svg() + "\n", encoding="utf-8")
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=a.chromium, headless=True, args=["--no-sandbox"]) if a.chromium else p.chromium.launch(headless=True)
        for name, size, maskable in (("icon-512.png", 512, False), ("icon-192.png", 192, False), ("icon-maskable-512.png", 512, True)):
            page = b.new_page(viewport={"width": size, "height": size})
            page.set_content(f'<html><body style="margin:0;background:transparent">{svg(maskable).replace("<svg ", f"<svg width={size} height={size} ", 1)}</body></html>')
            page.screenshot(path=str(ICONS / name), omit_background=True)
            page.close()
        b.close()
    print("wrote", ", ".join(sorted(f.name for f in ICONS.glob("icon*"))))


if __name__ == "__main__":
    main()
