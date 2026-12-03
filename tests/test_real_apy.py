"""Real-panel loader, audit, lag features (no leakage) and the conformal yield experiment, on a tiny synthetic file in the DES format."""
import numpy as np
import pandas as pd
import pytest

from cropdss import exp_apy_forecast as ex
from cropdss import real_apy as ra


def make_csv(tmp_path, drift=0.0, years=range(2005, 2019), seed=0, unit_kg=False):
    g = np.random.default_rng(seed)
    rows, i = [], 0
    for d in ["A", "B", "C", "D"]:
        for crop, base in (("Rice", 2.0), ("Maize", 1.5), ("Potato", 12.0)):
            for season in ("Kharif", "Rabi"):
                eff = g.normal(0, 0.1)
                for y in years:
                    area = float(g.integers(100, 5000))
                    yld = base * np.exp(eff + drift * (y - years[0]) / len(years) + g.normal(0, 0.08))
                    i += 1
                    rows.append((i, f"{y}-{y + 1}", "Manipur", d, crop, season, area, area * yld, yld * (1000 if unit_kg else 1)))
    rows.append((9999, "2010-2011", "Manipur", "A", "Rice", "Total", 10.0, 20.0, 2.0 * (1000 if unit_kg else 1)))               # aggregate row that must be dropped
    rows.append((9998, "2010-2011", "Assam", "A", "Rice", "Kharif", 10.0, 20.0, 2.0 * (1000 if unit_kg else 1)))               # other state
    p = tmp_path / "apy.csv"
    pd.DataFrame(rows, columns=["id", "year", "state_name", "district_name", "crop_name", "season", "area", "production", "yield"]).to_csv(p, index=False)
    return p


def test_loader_filters_state_converts_units_and_cleaner_drops_total_rows(tmp_path):
    for kg in (False, True):
        df = ra.load_panel(make_csv(tmp_path, unit_kg=kg))
        assert set(df["district"]) == {"A", "B", "C", "D"} and df["yield_t_ha"].between(0.5, 40).all()          # kg/ha exports are converted
        assert (df["season"] == "Total").sum() == 1 and (ra.clean_panel(df)["season"] == "Total").sum() == 0


def test_audit_reports_carry_forward_and_consistency(tmp_path):
    p = make_csv(tmp_path)
    df = ra.load_panel(p)
    df.loc[(df.district == "A") & (df.crop == "Rice") & (df.season == "Kharif") & (df.year0 == 2012), "yield_t_ha"] = df.loc[
        (df.district == "A") & (df.crop == "Rice") & (df.season == "Kharif") & (df.year0 == 2011), "yield_t_ha"].iloc[0]       # copy forward
    a = ra.audit_panel(df, era=(2005, 2018))
    assert a["yield_equals_production_over_area_rel_err"]["median"] < 1e-9 or a["yield_equals_production_over_area_rel_err"]["p99"] < 0.5
    assert a["carry_forward_by_year"][2012]["identical_yield_share"] == pytest.approx(1 / 24)
    assert a["total_season_rows"] == 1 and a["duplicate_keys"] == 0 and a["era_keys"] == 24 and a["era_keys_complete"] == 24


def test_lag_features_use_only_earlier_years(tmp_path):
    df = ra.clean_panel(ra.load_panel(make_csv(tmp_path)))
    f = ra.add_lag_features(df)
    key = ("A", "Rice", "Kharif")
    sub = df[(df.district == key[0]) & (df.crop == key[1]) & (df.season == key[2])].sort_values("year0")
    row = f[(f.district == key[0]) & (f.crop == key[1]) & (f.season == key[2]) & (f.year0 == 2010)].iloc[0]
    assert row["lag1"] == pytest.approx(np.log(sub[sub.year0 == 2009]["yield_t_ha"].iloc[0]))
    assert row["lag2"] == pytest.approx(np.log(sub[sub.year0 == 2008]["yield_t_ha"].iloc[0]))
    # perturbing the FUTURE (years > t) must not change features of year t
    df2 = df.copy()
    df2.loc[df2.year0 > 2010, "yield_t_ha"] *= 5
    row2 = ra.add_lag_features(df2)
    row2 = row2[(row2.district == key[0]) & (row2.crop == key[1]) & (row2.season == key[2]) & (row2.year0 == 2010)].iloc[0]
    for c in ("lag1", "lag2", "hist_mean", "last3_mean", "area_lag1", "peer_lag1"):
        assert row2[c] == pytest.approx(row[c])


def test_crosscheck_matches_hand_totals(tmp_path):
    df = ra.load_panel(make_csv(tmp_path))
    tot_a = df[(df.year0 == 2010) & (df.crop == "Rice") & (df.season != "Total")]["area_ha"].sum() / 1000
    r = ra.crosscheck(df, [{"label": "x", "year0": 2010, "crops": ["Rice"], "area_kha": tot_a, "production_kt": 1.0}])[0]
    assert r["area_rel_diff"] == pytest.approx(0.0, abs=1e-12)


def test_experiment_covers_in_exchangeable_splits_and_temporal_drift_breaks_stale_calibration(tmp_path):
    p = make_csv(tmp_path, drift=0.9)                                                   # strong upward trend: a real temporal shift
    m = ex.run(p, era=(2005, 2018), train_end=2013, cal_years=(2014, 2015), test_years=(2017, 2018), n_repeats=4, alpha=0.1)
    r = m["results"]
    assert 0.85 <= r["random_rows"]["coverage"]["mean"] <= 0.97 and r["leave_district"]["coverage"]["mean"] >= 0.8
    assert set(r) == {"random_rows", "leave_district", "temporal_stale", "temporal_recent"}
    assert m["protocol"]["n_rows_modelled"] > 0 and "carry_forward_by_year" in m["audit"]
    assert r["temporal_stale"]["coverage"]["mean"] < r["random_rows"]["coverage"]["mean"] - 0.05          # drift breaks stale calibration


def test_weather_mode_runs_paired_feature_sets_and_weather_helps_when_it_drives_yield(tmp_path):
    g = np.random.default_rng(3)
    rows, wrows, i = [], [], 0
    for d in ["A", "B", "C", "D"]:
        for crop, base in (("Rice", 2.0), ("Maize", 1.5)):
            for season in ("Kharif", "Rabi"):
                for y in range(2005, 2019):
                    rain = g.normal(1000, 200) if season == "Kharif" else g.normal(100, 30)
                    z = (rain - (1000 if season == "Kharif" else 100)) / (200 if season == "Kharif" else 30)
                    area = float(g.integers(100, 5000))
                    yld = base * np.exp(0.35 * z + g.normal(0, 0.03))
                    i += 1
                    rows.append((i, f"{y}-{y + 1}", "Manipur", d, crop, season, area, area * yld, yld))
                    wrows.append((d, y, season, 153 if season == "Kharif" else 151, rain))
    pcsv, wcsv = tmp_path / "apy.csv", tmp_path / "w.csv"
    pd.DataFrame(rows, columns=["id", "year", "state_name", "district_name", "crop_name", "season", "area", "production", "yield"]).to_csv(pcsv, index=False)
    w = pd.DataFrame(wrows, columns=["district", "year0", "season_class", "n_days", "rain_total_mm"]).drop_duplicates(["district", "year0", "season_class"])
    w.to_csv(wcsv, index=False)
    m = ex.run(pcsv, era=(2005, 2018), train_end=2013, cal_years=(2014, 2015), test_years=(2017, 2018), n_repeats=4, weather_csv=wcsv)
    assert m["weather_features"] == ["rain_total_mm"] and "results_with_weather" in m
    base, with_w = m["results"]["random_rows"], m["results_with_weather"]["random_rows"]
    assert with_w["mae_log_model_fresh"]["mean"] < 0.9 * base["mae_log_model_fresh"]["mean"]           # weather drives yield here: a clear gain even with ~200 rows
    assert 0.8 <= with_w["coverage"]["mean"] <= 0.97
