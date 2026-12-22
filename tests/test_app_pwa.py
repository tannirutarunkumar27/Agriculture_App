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


def test_app_never_sets_html_from_data_and_stores_only_the_four_known_keys():
    js = {p.name: p.read_text() for p in WEB.glob("*.js")}
    for name, src in js.items():
        assert "innerHTML" not in src and "insertAdjacentHTML" not in src and "eval(" not in src, name
        assert "XMLHttpRequest" not in src and "sendBeacon" not in src, name
        if name != "offline.js":
            assert "localStorage" not in src, f"{name}: storage goes through offline.js"
    keys = set(re.findall(r'"(cropadvisor\.\w+)"', js["offline.js"]))
    assert keys == {"cropadvisor.lang", "cropadvisor.last", "cropadvisor.fields", "cropadvisor.account"}


def test_location_is_asked_in_one_place_and_coarsened_before_use():
    js = {p.name: p.read_text() for p in WEB.glob("*.js")}
    assert [n for n, s in js.items() if "geolocation" in s] == ["place.js"]
    place = js["place.js"]
    assert "round1(p.coords.latitude)" in place and "round1(p.coords.longitude)" in place      # 0.1 degree, about 11 km
    assert "Math.round(x * 10) / 10" in place
    assert "enableHighAccuracy: false" in place
    # the only outside host the app talks to is NASA POWER, and only with the rounded point
    hosts = {h for s in js.values() for h in re.findall(r"https://([\w.-]+)", s)}
    assert hosts == {"power.larc.nasa.gov"}
    assert "round1(lon)" in place and "round1(lat)" in place and 'credentials: "omit"' in place


def test_places_table_covers_india_with_sane_climate():
    d = json.loads((WEB / "places.json").read_text())
    assert len(d["states"]) == 36 and len(d["districts"]) > 700
    assert "ODbL" in d["_licence"] and "NASA POWER" in d["_licence"]
    for name, si, lat, lon, t, rain, rh in d["districts"]:
        assert 0 <= si < 36 and 6 <= lat <= 38 and 68 <= lon <= 98, name
        assert len(t) == len(rain) == len(rh) == 12
        assert all(-25 < x < 40 for x in t) and all(0 <= x < 60 for x in rain) and all(5 < x <= 100 for x in rh), name
    annual = {r[0]: sum(r[5]) * 30.44 for r in d["districts"]}
    assert annual["Jaisalmer"] < 400 < 2000 < annual["East Khasi Hills"]                      # desert dry, Meghalaya wet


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


def test_manifest_identity_and_background_match_the_app():
    m = json.loads((WEB / "manifest.webmanifest").read_text())
    assert m["id"] and m["lang"] == "en"
    css = (WEB / "style.css").read_text()
    assert f"--paper:{m['background_color']}" in css                 # splash screen colour equals the page colour


def test_back_button_stays_inside_the_app_and_share_is_user_initiated():
    js = (WEB / "app.js").read_text(encoding="utf-8")
    assert 'addEventListener("popstate"' in js and "history.pushState" in js            # Back goes to the previous screen, not out of the app
    assert "navigator.share" in js and "onclick: () => shareResult" in js              # nothing is shared unless the farmer taps the button
    for key in ("share", "copied", "install_app"):
        assert f'"{key}"' in js or f"t(\"{key}\")" in js
    sw = (WEB / "sw.js").read_text()
    assert 'VERSION = "v8"' in sw                                                       # shell changed: old caches are replaced


def test_place_names_are_shown_without_macrons_but_keys_keep_the_table_spelling():
    js = (WEB / "app.js").read_text(encoding="utf-8")
    assert "const plain =" in js and "plain(c.state)" in js


def test_result_page_leads_with_the_verdict_and_keeps_the_stamp_before_the_evidence():
    js = (WEB / "app.js").read_text(encoding="utf-8")
    body = js[js.index("function renderResult()"):]
    tiers, stamp, clim = body.index('class: "tiers"'), body.index('class: "stamp"'), body.index("kids.push(climateCard(")
    assert tiers < stamp < clim                     # advice, then the not-validated stamp, then the climate evidence


def _lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def _ratio(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def test_theme_tokens_keep_text_at_aa_contrast_in_light_and_dark():
    css = (WEB / "style.css").read_text()
    blocks = re.findall(r"(:root\{|:root:not\(\[data-theme=light\]\)\{)(.*?)\}\}?\n", css, re.S)
    light = dict(re.findall(r"--([\w-]+):(#[0-9a-fA-F]{3,6})", css[css.index(":root{"):css.index("@media (prefers-color-scheme:dark)")]))
    dark = dict(re.findall(r"--([\w-]+):(#[0-9a-fA-F]{3,6})", css[css.index(":root[data-theme=dark]{"):css.index("*{box-sizing")]))
    light["surface"] = "#ffffff"
    for name, t in (("light", light), ("dark", dark)):
        pairs = [("ink", "paper"), ("ink", "surface"), ("ink-2", "paper"), ("ink-2", "surface"), ("on-haldi", "haldi"),
                 ("paddy", "good-bg"), ("amber", "warn-bg"), ("laterite", "bad-bg"), ("laterite", "surface"), ("paddy", "surface")]
        for fg, bg in pairs:
            assert _ratio(t[fg], t[bg]) >= 4.5, f"{name}: {fg} {t[fg]} on {bg} {t[bg]} = {_ratio(t[fg], t[bg]):.2f}"


def test_art_and_icons_exist_and_the_manifest_colours_match_the_theme():
    m = json.loads((WEB / "manifest.webmanifest").read_text())
    css = (WEB / "style.css").read_text()
    assert f"--ink:{m['theme_color']}" in css and f"--paper:{m['background_color']}" in css
    assert f'content="{m["theme_color"]}"' in (WEB / "index.html").read_text()
    from struct import unpack
    for name, size in (("icon-192.png", 192), ("icon-512.png", 512), ("icon-maskable-512.png", 512)):
        head = (WEB / "icons" / name).read_bytes()[:24]
        assert head[:8] == b"\x89PNG\r\n\x1a\n" and unpack(">II", head[16:24]) == (size, size)


def test_ux_pass_language_change_keeps_place_and_optional_steps_can_be_skipped():
    js = (WEB / "app.js").read_text(encoding="utf-8")
    assert 'go("lang", { returnTo: state.screen })' in js and "state.returnTo" in js          # changing language mid-flow returns to the same screen
    assert "async function saveFieldNow()" in js and 'class: "linkish save-now"' in js        # save as soon as the place is known
    assert "state.step >= 2 && state.step < list.length - 1" in js                           # but not before the place step is done
    assert 'e.key === "Enter"' in js                                                          # Enter = the main button
    assert "function showClimate()" in js and js.count("showClimate()") >= 3                  # climate card is brought into view
    css = (WEB / "style.css").read_text()
    assert "h1.q.long" in css
