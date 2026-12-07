import json
import re
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "app" / "web"


def test_manifest_is_installable():
    m = json.loads((WEB / "manifest.webmanifest").read_text())
    assert m["display"] == "standalone" and m["start_url"] and m["name"] and m["short_name"]
    sizes = {(i["sizes"], i["purpose"]) for i in m["icons"]}
    assert ("192x192", "any") in sizes and ("512x512", "any") in sizes and ("512x512", "maskable") in sizes
    for i in m["icons"]:
        assert (WEB / i["src"]).is_file()


def test_service_worker_precaches_files_that_exist_and_every_language():
    sw = (WEB / "sw.js").read_text()
    shell = re.findall(r'"([^"]+)"', re.search(r"const SHELL = \[(.*?)\];", sw, re.S).group(1))
    for f in shell:
        assert f == "./" or (WEB / f).is_file(), f
    langs = re.findall(r'"(\w+)"', re.search(r"const LANGS = \[(.*?)\];", sw, re.S).group(1))
    assert sorted(langs) == sorted(p.stem for p in (WEB / "locales").glob("*.json"))
    i18n = (WEB / "i18n.js").read_text()
    assert sorted(re.findall(r'\["(\w+)", "', i18n)) == sorted(langs)


def test_app_never_sets_html_from_data_and_never_stores_more_than_language_and_last_advice():
    app = (WEB / "app.js").read_text()
    assert "innerHTML" not in app and "insertAdjacentHTML" not in app and "eval(" not in app
    off = (WEB / "offline.js").read_text()
    assert set(re.findall(r'"(cropadvisor\.\w+)"', off)) == {"cropadvisor.lang", "cropadvisor.last"}
    assert "geolocation" not in app and "XMLHttpRequest" not in app


def test_class_intervals_are_ordered_and_inside_api_limits():
    c = json.loads((WEB / "classes.json").read_text())
    from app.server.main import LIMITS
    for feat in ("temperature", "ph", "rainfall"):
        lo_lim, hi_lim = LIMITS[feat]
        for name, (lo, hi) in c[feat].items():
            assert lo < hi and lo_lim <= lo and hi <= hi_lim, (feat, name)


def test_every_icon_and_font_the_app_uses_is_shipped_with_its_licence():
    import importlib.util
    spec = importlib.util.spec_from_file_location("vendor", WEB.parents[1] / "scripts" / "vendor_ui_assets.py")
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    used = {f"{v.emoji_hex(e)}.svg" for e in v.app_emoji((WEB / "app.js").read_text(encoding="utf-8"))}
    shipped = set(json.loads((WEB / "icons" / "om" / "list.json").read_text()))
    assert used == shipped, used ^ shipped
    assert all((WEB / "icons" / "om" / f).is_file() for f in shipped)
    assert (WEB / "icons" / "om" / "LICENSE.txt").is_file() and (WEB / "fonts" / "OFL.txt").is_file()
    fonts = re.findall(r"url\((fonts/[^)]+)\)", (WEB / "fonts.css").read_text())
    assert fonts and all((WEB / f).is_file() for f in fonts)
    assert "OpenMoji" in (WEB / "app.js").read_text(encoding="utf-8")   # CC BY-SA credit shown in the app
