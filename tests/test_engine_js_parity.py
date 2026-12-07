"""The in-browser engine (app/web/engine.js) must give exactly what the Python advisor gives: same tiers, scores, reasons, notes, order, factors and notices.

Runs node on golden requests. A synthetic knowledge base (edge cases: zero-width ramps, a crop without a rainfall envelope, a crop without soil rules) always runs; the real EcoCrop
table is checked too when app/server/data/envelopes.csv exists locally (it is gitignored)."""

from __future__ import annotations

import itertools
import json
import random
import shutil
import subprocess
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from app.server.main import AdviceRequest, _payload  # noqa: E402
from cropdss.advisor import Advisor  # noqa: E402
from cropdss.knowledge import Envelope, KnowledgeBase  # noqa: E402
from cropdss.recommend import FACTORS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="node is not installed")

CROPS = ["alpha", "beta", "gamma", "delta", "eps"]
FEATS = ["temperature", "ph", "rainfall"]
ENVS = [("alpha", "temperature", 10, 18, 28, 36), ("alpha", "ph", 4.5, 5.5, 7.0, 8.5), ("alpha", "rainfall", 400, 900, 1600, 2600),
        ("beta", "temperature", 15, 15, 30, 30), ("beta", "ph", 5.0, 6.0, 6.0, 8.0), ("beta", "rainfall", 200, 500, 800, 1200),
        ("gamma", "temperature", 5, 12, 22, 30), ("gamma", "ph", 6.0, 6.5, 8.0, 9.0),                                      # no rainfall envelope
        ("delta", "temperature", 18, 24, 32, 40), ("delta", "ph", 4.0, 5.0, 6.5, 7.5), ("delta", "rainfall", 1000, 1500, 2500, 4000),
        ("eps", "temperature", 8, 20, 25, 33), ("eps", "rainfall", 300, 300, 1000, 1500)]
SOIL = {"alpha": {"texture": {"optimal": ["medium"], "tolerated": ["light", "medium", "heavy"]}, "drainage": {"optimal": ["good"], "tolerated": ["good", "excessive"]}},
        "beta": {"salinity": {"optimal": ["low"], "tolerated": ["low", "medium"]}, "texture": {"optimal": ["light", "medium"], "tolerated": ["light", "medium"]}},
        "delta": {"drainage": {"optimal": ["poor"], "tolerated": ["poor", "good"]}}}
TABLES = {"seasons": {"alpha": ["kharif"], "beta": ["rabi", "zaid"], "delta": ["kharif", "rabi"]}, "family": {"alpha": "poaceae", "beta": "fabaceae", "gamma": "poaceae", "eps": "solanaceae"},
          "legumes": ["beta"]}


def _requests(crops, seed=0, n=400):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        r = {}
        for f, (lo, hi) in {"temperature": (-10, 50), "ph": (3, 11), "rainfall": (0, 5000)}.items():
            u = rnd.random()
            if u < 0.3:
                continue
            a = round(rnd.uniform(lo, hi), 1)
            r[f] = a if u < 0.6 else {"lo": a, "hi": round(min(hi, a + rnd.uniform(0, (hi - lo) / 4)), 1)}
        for f, opts in {"season": ["kharif", "rabi", "zaid"], "irrigation": ["irrigated", "rainfed"], "texture": ["light", "medium", "heavy"],
                        "drainage": ["poor", "good", "excessive"], "salinity": ["low", "medium", "high"], "previous_crop": crops}.items():
            if rnd.random() < 0.5:
                r[f] = rnd.choice(opts)
        for k, mx in {"n": 900, "p": 60, "k": 600}.items():
            if rnd.random() < 0.3:
                r[f"{k}_kg_ha"] = round(rnd.uniform(0, mx), 1)
        out.append(r)
    # exact boundary values (ramp ends, plateau edges) and the abstain case
    out += [{"temperature": 15, "ph": 6.0}, {"temperature": 30, "ph": 8.0}, {"temperature": {"lo": 10, "hi": 36}, "rainfall": 300}, {"ph": 6.0}, {}]
    return out


def _python(advisor, req):
    r = AdviceRequest(**req)
    numeric = {f: ((v.lo, v.hi) if hasattr(v, "lo") else v) for f in ("temperature", "ph", "rainfall") if (v := getattr(r, f)) is not None}
    res = advisor.advise(numeric, r.season, r.irrigation, r.previous_crop, {"texture": r.texture, "drainage": r.drainage, "salinity": r.salinity},
                         {"n": r.n_kg_ha, "p": r.p_kg_ha, "k": r.k_kg_ha})
    return json.loads(json.dumps(_payload(res, r)))


def _node(data, reqs):
    p = subprocess.run([NODE, str(ROOT / "tests" / "js" / "run_engine.mjs")], input=json.dumps({"data": data, "requests": reqs}), capture_output=True, text=True, timeout=120, check=True)
    return json.loads(p.stdout)


def _same(a, b, path="$"):
    if isinstance(a, float) or isinstance(b, float):
        assert a is not None and b is not None and abs(float(a) - float(b)) < 1e-12, f"{path}: {a!r} != {b!r}"
    elif isinstance(a, dict):
        assert set(a) == set(b), f"{path}: keys {sorted(set(a) ^ set(b))}"
        for k in a:
            _same(a[k], b[k], f"{path}.{k}")
    elif isinstance(a, list):
        assert len(a) == len(b), f"{path}: length {len(a)} != {len(b)}"
        for i, (x, y) in enumerate(zip(a, b, strict=True)):
            _same(x, y, f"{path}[{i}]")
    else:
        assert a == b, f"{path}: {a!r} != {b!r}"


def _check(advisor, data, reqs):
    js = _node(data, reqs)
    for req, out in zip(reqs, js, strict=True):
        assert "error" not in out, (req, out)
        _same(_python(advisor, req), out)


def test_js_engine_matches_python_on_synthetic_kb():
    kb = KnowledgeBase([Envelope(c, f, a, b, d, e, "test") for c, f, a, b, d, e in ENVS], CROPS, FEATS)
    adv = Advisor(kb, TABLES["seasons"], TABLES["family"], TABLES["legumes"], soil_rules={c: {f: (r["optimal"], r["tolerated"]) for f, r in fr.items()} for c, fr in SOIL.items()})
    env = {}
    for c, f, a, b, d, e in ENVS:
        env.setdefault(c, {})[f] = [a, b, d, e]
    data = {"crops": CROPS, "features": FEATS, "envelopes": env, "soil_rules": SOIL, **TABLES, "factors": list(FACTORS)}
    _check(adv, data, _requests(CROPS))


def test_js_engine_rejects_what_the_api_rejects():
    data = {"crops": CROPS, "features": FEATS, "envelopes": {}, "soil_rules": {}, "seasons": {}, "family": {}, "legumes": [], "factors": list(FACTORS)}
    bad = [{"ph": 2.0}, {"temperature": {"lo": 30, "hi": 20}}, {"rainfall": 20000}, {"previous_crop": "nope", "ph": 6, "temperature": 20}, {"texture": "sandy", "ph": 6}, {"n_kg_ha": -1, "ph": 6}]
    assert all("error" in o for o in _node(data, bad))


@pytest.mark.skipif(not (ROOT / "app" / "server" / "data" / "envelopes.csv").exists(), reason="EcoCrop envelopes are gitignored; run scripts/export_envelopes.py")
def test_js_engine_matches_python_on_every_picture_answer():
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    from build_static_app import engine_data

    from app.server.crops import load_kb, load_soil, load_tables
    kb, soil, tables = load_kb(), load_soil(), load_tables()
    adv = Advisor(kb, tables.get("seasons"), tables.get("family"), tables.get("legumes", ()), soil_rules={c: {f: (r["optimal"], r["tolerated"]) for f, r in fr.items()} for c, fr in soil.items()})
    classes = json.loads((ROOT / "app" / "web" / "classes.json").read_text())
    iv = lambda k: [None] + [{"lo": a, "hi": b} for a, b in classes[k].values()]  # noqa: E731
    reqs = []
    for t, p, r, s, i in itertools.product(iv("temperature"), iv("ph"), iv("rainfall"), [None, "kharif", "rabi", "zaid"], [None, "irrigated", "rainfed"]):
        req = {k: v for k, v in {"temperature": t, "ph": p, "rainfall": r, "season": s, "irrigation": i}.items() if v is not None}
        reqs.append(req)
    reqs += _requests(list(kb.crops), seed=1, n=300)
    _check(adv, engine_data(kb, soil, tables), reqs)
