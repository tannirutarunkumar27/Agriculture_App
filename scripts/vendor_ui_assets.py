"""Copy the app's font and icon files from their published packages into app/web (run again after changing icons in app.js).

Sources (pinned; install them anywhere first, e.g. in a scratch folder):
    npm install --ignore-scripts openmoji@17.0.0 \
      @fontsource-variable/baloo-2@5.3.1 @fontsource-variable/baloo-da-2@5.3.1 @fontsource-variable/baloo-bhai-2@5.3.1 \
      @fontsource-variable/baloo-paaji-2@5.3.1 @fontsource-variable/baloo-tamma-2@5.3.1 @fontsource-variable/baloo-chettan-2@5.3.1 \
      @fontsource-variable/baloo-bhaina-2@5.3.1 @fontsource-variable/baloo-thambi-2@5.3.1 @fontsource-variable/baloo-tammudu-2@5.3.1
    python scripts/vendor_ui_assets.py path/to/node_modules

* Font: the Baloo 2 family by Ek Type (github.com/EkType/Baloo2), SIL Open Font License 1.1, packaged by Fontsource.
  One design per Indian script (Baloo 2 = Devanagari and Latin, Da = Bengali/Assamese, Bhai = Gujarati, Paaji = Gurmukhi,
  Tamma = Kannada, Chettan = Malayalam, Bhaina = Odia, Thambi = Tamil, Tammudu = Telugu). They are joined under one CSS
  family with unicode-range, so a phone downloads only the scripts it actually shows.
* Icons: OpenMoji 17 (github.com/hfg-gmuend/openmoji), CC BY-SA 4.0, credited in the app. Only the icons app.js uses are copied.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "app" / "web"
FAMILY = "Baloo"
SCRIPTS = {  # package -> script subset it contributes (Latin comes from baloo-2 only)
    "baloo-2": ["latin", "latin-ext", "devanagari"],
    "baloo-da-2": ["bengali"], "baloo-bhai-2": ["gujarati"], "baloo-paaji-2": ["gurmukhi"],
    "baloo-tamma-2": ["kannada"], "baloo-chettan-2": ["malayalam"], "baloo-bhaina-2": ["oriya"],
    "baloo-thambi-2": ["tamil"], "baloo-tammudu-2": ["telugu"],
}
FACE = re.compile(r"/\* (?P<name>[\w-]+)-wght-normal \*/\s*@font-face \{(?P<body>.*?)\}", re.S)


def emoji_hex(e: str) -> str:
    return "-".join(f"{ord(c):X}" for c in e if ord(c) != 0xFE0F)


def app_emoji(src: str) -> list[str]:
    """Every string literal in app.js made only of emoji (the icon table and screen icons)."""
    src = re.sub(r"\\u([0-9A-Fa-f]{4})", lambda m: chr(int(m[1], 16)), src)   # OpenMoji extras are written as \uE0C4 escapes
    out = set()
    for s in re.findall(r'"([^"\x00-\x7f]+)"', src):
        if all(ord(c) > 0x2000 for c in s) and emoji_hex(s):
            out.add(s)
    return sorted(out)


def fonts(nm: Path) -> None:
    dst = WEB / "fonts"
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    css = [f"/* {FAMILY}: Baloo 2 family by Ek Type, SIL OFL 1.1 (see fonts/OFL.txt); built by scripts/vendor_ui_assets.py. */"]
    for pkg, subsets in SCRIPTS.items():
        d = nm / "@fontsource-variable" / pkg
        text = (d / "index.css").read_text()
        for m in FACE.finditer(text):
            subset = m["name"].removeprefix(f"{pkg}-")
            if subset not in subsets:
                continue
            f = f"{m['name']}-wght-normal.woff2"
            shutil.copy2(d / "files" / f, dst / f)
            rng = re.search(r"unicode-range:\s*([^;]+);", m["body"]).group(1)
            css.append(f"@font-face{{font-family:'{FAMILY}';font-style:normal;font-display:swap;font-weight:400 800;"
                       f"src:url(fonts/{f}) format('woff2-variations'),url(fonts/{f}) format('woff2');unicode-range:{rng}}}")
    shutil.copy2(nm / "@fontsource-variable" / "baloo-2" / "LICENSE", dst / "OFL.txt")
    (WEB / "fonts.css").write_text("\n".join(css) + "\n")


def icons(nm: Path) -> None:
    om = nm / "openmoji"
    dst = WEB / "icons" / "om"
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    names = []
    for e in app_emoji((WEB / "app.js").read_text(encoding="utf-8")):
        h = emoji_hex(e)
        src = om / "color" / "svg" / f"{h}.svg"
        if not src.exists():
            sys.exit(f"OpenMoji has no icon for {e} ({h}); pick another emoji in app.js")
        shutil.copy2(src, dst / f"{h}.svg")
        names.append(f"{h}.svg")
    shutil.copy2(om / "LICENSE.txt", dst / "LICENSE.txt")
    (dst / "list.json").write_text(json.dumps(sorted(set(names))) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    nm = Path(sys.argv[1])
    fonts(nm)
    icons(nm)
    print("fonts:", len(list((WEB / "fonts").glob("*.woff2"))), "icons:", len(json.loads((WEB / "icons/om/list.json").read_text())))
