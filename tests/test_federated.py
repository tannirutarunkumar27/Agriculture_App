"""Federated learning (numpy): ridge equals scikit-learn, FedAvg converges to the central solution on IID clients, weighting, FedProx, personalisation."""
import numpy as np
import pytest
from sklearn.linear_model import Ridge

from cropdss import exp_federated as ef
from cropdss import federated as fl
from tests.test_real_apy import make_csv


def _data(n=400, p=5, seed=0, noise=0.1, w=None):
    g = np.random.default_rng(seed)
    X = g.normal(size=(n, p))
    w = np.array([1.0, -2.0, 0.5, 0.0, 3.0]) if w is None else w
    return X, X @ w + 0.7 + g.normal(0, noise, n)


def test_ridge_fit_matches_sklearn_with_unpenalised_intercept():
    X, y = _data()
    lam = 0.05
    w = fl.ridge_fit(fl.add_intercept(X), y, lam)
    sk = Ridge(alpha=len(y) * lam).fit(X, y)
    assert np.allclose(w[:-1], sk.coef_, atol=1e-6) and w[-1] == pytest.approx(sk.intercept_, abs=1e-6)


def test_fedavg_on_iid_clients_converges_to_the_central_solution():
    X, y = _data(n=1000)
    parts = np.array_split(np.arange(1000), 5)
    cl = [(fl.add_intercept(X[i]), y[i]) for i in parts]
    w = fl.fedavg(cl, rounds=300, epochs=1, lr=0.2, lam=0.01, batch=10_000, seed=0)            # full-batch local steps
    wc = fl.ridge_fit(fl.add_intercept(X), y, 0.01)
    assert np.linalg.norm(w - wc) < 0.05


def test_aggregation_is_weighted_by_client_size(monkeypatch):
    sizes = [10, 30]
    cl = [(np.ones((n, 2)), np.zeros(n)) for n in sizes]
    consts = iter([np.array([1.0, 1.0]), np.array([5.0, 5.0])])
    monkeypatch.setattr(fl, "local_sgd", lambda *a, **k: next(consts))
    w = fl.fedavg(cl, rounds=1, epochs=1, lr=0.1, lam=0.0)
    assert np.allclose(w, (10 * 1.0 + 30 * 5.0) / 40)


def test_fedprox_keeps_the_local_model_closer_to_the_global_one():
    X, y = _data(n=200)
    Xi = fl.add_intercept(X)
    w0 = np.zeros(Xi.shape[1])
    free = fl.local_sgd(w0, Xi, y, epochs=20, lr=0.1, lam=0.0, batch=32, rng=np.random.default_rng(0))
    prox = fl.local_sgd(w0, Xi, y, epochs=20, lr=0.1, lam=0.0, batch=32, rng=np.random.default_rng(0), prox_center=w0, mu=5.0)
    assert np.linalg.norm(prox - w0) < 0.5 * np.linalg.norm(free - w0)


def test_personalisation_helps_a_client_whose_relationship_differs():
    X1, y1 = _data(n=300, seed=1, w=np.array([1.0, 0, 0, 0, 0]))
    X2, y2 = _data(n=300, seed=2, w=np.array([-1.0, 0, 0, 0, 0]))
    cl = [(fl.add_intercept(X1), y1), (fl.add_intercept(X2), y2)]
    wg = fl.fedavg(cl, rounds=50, epochs=1, lr=0.1, lam=0.0, batch=64, seed=0)
    wp = fl.personalise(wg, *cl[0], steps_epochs=30, lr=0.1, lam=0.0, batch=64, seed=0)
    err = lambda w: float(np.mean((cl[0][0] @ w - y1) ** 2))  # noqa: E731
    assert err(wp) < 0.5 * err(wg)


def test_communication_cost_counts_both_directions():
    assert fl.communication_cost(rounds=3, n_clients=4, n_params=10, bytes_per_param=8) == 3 * 4 * 10 * 8 * 2


def test_experiment_structure_and_determinism(tmp_path):
    p = make_csv(tmp_path)
    kw = dict(era=(2005, 2018), train_end=2013, test_years=(2016, 2017), early_train_end=2010, early_test_years=(2011, 2012), n_repeats=2, rounds=15, epochs=1)
    a, b = ef.run(p, **kw), ef.run(p, **kw)
    assert a["results"] == b["results"]
    r = a["results"]
    assert set(r) == {"cold_start", "temporal_late", "temporal_early"}
    assert {"persistence", "central", "local", "fedavg", "fedprox", "fedavg_personalised"} <= set(r["temporal_late"])
    assert set(r["cold_start"]) == {"persistence", "central", "fedavg", "fedprox"}                      # no local / personalised arm for a client that never participates
    assert a["protocol"]["clients"] == ["A", "B", "C", "D"] and r["temporal_late"]["fedavg"]["comm_bytes"] > 0
