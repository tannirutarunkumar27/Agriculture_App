"""SoilGrids downloader: unit conversion, depth weighting and the masked-pixel fallback, with the network mocked."""
import importlib.util
import sys
import types
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if "requests" not in sys.modules:                      # the sibling download scripts import `requests` at module level; it is not a pinned test dependency
    try:
        import requests  # noqa: F401
    except ImportError:
        sys.modules["requests"] = types.ModuleType("requests")
sys.path.insert(0, str(REPO / "scripts"))
spec = importlib.util.spec_from_file_location("dsg", REPO / "scripts" / "download_soilgrids_districts.py")
dsg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dsg)


def _payload(vals):
    layers = []
    for name, d, per_depth in vals:
        layers.append({"name": name, "unit_measure": {"d_factor": d},
                       "depths": [{"label": lab, "values": {"mean": v}} for lab, v in per_depth.items()]})
    return {"properties": {"layers": layers}}


class _FakeRequests:
    """Stands in for the ``requests`` module (not a test dependency); ``get`` is replaced per test."""

    class RequestException(Exception):
        pass

    get = None


class _R:
    def __init__(self, js, code=200):
        self._js, self.status_code = js, code

    def json(self):
        return self._js


def test_depth_weighted_mean_and_units(monkeypatch):
    js = _payload([("phh2o", 10, {"0-5cm": 50, "5-15cm": 56}), ("nitrogen", 100, {"0-5cm": 300, "5-15cm": 240}), ("clay", 10, {"0-5cm": 300, "5-15cm": 300})])
    _FakeRequests.get = staticmethod(lambda *a, **k: _R(js))
    monkeypatch.setitem(sys.modules, "requests", _FakeRequests)
    out = dsg.query(10.0, 76.0)
    assert abs(out["phh2o"] - (5 * 5.0 + 10 * 5.6) / 15) < 1e-9          # weights 5 cm and 10 cm, pH*10 -> pH
    assert abs(out["nitrogen"] - (5 * 3.0 + 10 * 2.4) / 15) < 1e-9       # cg/kg -> g/kg
    assert abs(out["clay"] - 30.0) < 1e-9                                 # g/kg -> percent


def test_masked_pixel_returns_none_and_ring_fallback(monkeypatch):
    masked = _payload([("phh2o", 10, {"0-5cm": None, "5-15cm": None})])
    ok = _payload([("phh2o", 10, {"0-5cm": 60, "5-15cm": 60})])
    calls = []

    def fake_get(url, params=None, timeout=None):
        calls.append(dict(params)["lat"])
        return _R(masked if len(calls) == 1 else ok)

    _FakeRequests.get = staticmethod(fake_get)
    monkeypatch.setitem(sys.modules, "requests", _FakeRequests)
    assert dsg.query(9.0, 76.0) is None
    calls.clear()
    vals, note = dsg.sample(9.0, 76.0)
    assert abs(vals["phh2o"] - 6.0) < 1e-9 and "ring" in note
