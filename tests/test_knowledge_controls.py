import numpy as np

from cropdss import exp_knowledge_controls as k
from cropdss.knowledge import Envelope, KnowledgeBase


def _kb():
    crops, feats = ["a", "b", "c"], ["t", "h"]
    envs = [Envelope(c, f, lo, lo + 1, lo + 2, lo + 3, source="test") for c, lo in zip(crops, (0.0, 4.0, 8.0), strict=True) for f in feats]
    return KnowledgeBase(envs, crops, feats)


def test_range_matched_keeps_widths_and_stays_in_range():
    kb = _kb()
    lo, hi = np.array([0.0, 0.0]), np.array([20.0, 20.0])
    rm = kb.range_matched(lo, hi, seed=3)
    for key, e in kb.env.items():
        r = rm.env[key]
        assert np.isclose(r.vmax - r.vmin, e.vmax - e.vmin) and np.isclose(r.opt_hi - r.opt_lo, e.opt_hi - e.opt_lo)
        assert r.vmin >= 0.0 - 1e-9 and r.vmax <= 20.0 + 1e-9
    assert any(not np.isclose(rm.env[key].vmin, kb.env[key].vmin) for key in kb.env)


def test_jittered_zero_is_identity_and_shift_keeps_widths():
    kb = _kb()
    j0 = kb.jittered(0.0, seed=1)
    assert all(np.isclose(j0.env[key].vmin, kb.env[key].vmin) for key in kb.env)
    j = kb.jittered(0.5, seed=1)
    for key, e in kb.env.items():
        assert np.isclose(j.env[key].vmax - j.env[key].vmin, e.vmax - e.vmin)
    assert any(not np.isclose(j.env[key].vmin, kb.env[key].vmin) for key in kb.env)


def test_synthetic_true_box_covers_labels():
    X, y, crops, feats, kb = k.synthetic_dataset(0, n_classes=5, n_per_class=60)
    assert X.shape == (300, 7) and len(crops) == 5
    v = kb.violation_counts(X)
    assert (v[np.arange(len(y)), y] > 0).mean() < 0.01                 # the true envelope contains (almost) every labelled row


def test_augment_adds_rows_only_for_rare_covered_crops():
    kb = _kb()
    rng = np.random.default_rng(0)
    Xtr = rng.uniform(0, 12, size=(40, 2))
    ytr = np.array([0] * 30 + [1] * 10)                                 # class 2 has 0 rows, class 1 has 10, class 0 has 30
    Xa, ya = k._augment(Xtr, ytr, kb, n_pseudo=7, min_rows=20, seed=0)
    assert len(ya) == 40 + 7 * 2 and set(ya[40:]) == {1, 2}
    assert np.all((Xa[40:47, 0] >= kb.env[("b", "t")].opt_lo) & (Xa[40:47, 0] <= kb.env[("b", "t")].opt_hi))


def test_dense_labels_and_fit_predict_handle_missing_classes():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(60, 3))
    y = np.array([0, 2, 5] * 20)
    p = k._fit_predict(X, y, X[:4], seed=0, n_classes=7)
    assert p.shape == (4, 7) and np.allclose(p.sum(axis=1), 1.0) and p[:, [1, 3, 4, 6]].sum() == 0


def test_range_matched_handles_envelope_as_wide_as_range():
    kb = _kb()                                                           # hard width 3.0
    rm = kb.range_matched(np.array([0.0, 0.0]), np.array([3.0, 3.0]), seed=0)
    assert all(np.isfinite(e.vmin) for e in rm.env.values())
