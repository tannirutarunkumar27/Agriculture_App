import numpy as np
import pandas as pd
import pytest

from cropdss import weather as w

HEADER = "NASA/POWER Source Native Resolution Daily Data\nLocation: ...\n-BEGIN HEADER-\nsomething\n-END HEADER-\n"


def power_text(start="2010-05-01", end="2012-06-30", rain=None):
    days = pd.date_range(start, end)
    r = np.where(days.month.isin([6, 7, 8, 9]), 10.0, 0.0) if rain is None else rain
    lines = ["YEAR,MO,DY,PRECTOTCORR,T2M,T2M_MAX,T2M_MIN,RH2M"]
    for d, x in zip(days, r, strict=True):
        lines.append(f"{d.year},{d.month},{d.day},{x},20.0,26.0,15.0,-999")
    return HEADER + "\n".join(lines) + "\n"


def test_parse_skips_header_and_maps_missing_values():
    df = w.read_power_csv(power_text())
    assert list(df.columns) == ["date", "rain_mm", "t_mean", "t_max", "t_min", "rh"]
    assert df["rh"].isna().all() and df["date"].iloc[0] == pd.Timestamp("2010-05-01") and df["rain_mm"].max() == 10.0


def test_season_features_by_hand():
    days = pd.date_range("2010-05-01", "2012-06-30")
    rain = np.zeros(len(days))
    kh = (days >= "2010-06-01") & (days <= "2010-10-31")
    rain[kh] = 5.0                                                          # every Kharif-2010 day rainy: 153 days * 5 mm
    d = days.get_loc(pd.Timestamp("2010-07-10"))
    rain[d: d + 12] = 0.0                                                   # a 12-day dry spell inside Kharif 2010
    daily = w.read_power_csv(power_text(rain=rain))
    f = w.season_features(daily, "X", [2010, 2011])
    k = f[(f.year0 == 2010) & (f.season_class == "Kharif")].iloc[0]
    assert k["n_days"] == 153 and k["rain_total_mm"] == pytest.approx(5.0 * (153 - 12)) and k["rainy_days"] == 153 - 12 and k["dry_spell_max"] == 12
    r = f[(f.year0 == 2010) & (f.season_class == "Rabi")].iloc[0]
    assert r["n_days"] == 151 and r["rain_total_mm"] == 0.0 and r["dry_spell_max"] == 151                # Nov 2010 .. Mar 2011
    assert f[(f.year0 == 2011) & (f.season_class == "Rabi")].iloc[0]["n_days"] == 152                    # Nov 2011 .. Mar 2012 (leap year)
    assert w.season_features(daily, "X", [2012]).query("season_class == 'Rabi'").empty                  # Rabi 2012 would need data after June 2012


def test_join_uses_the_right_season_and_drops_incomplete_ones():
    daily = w.read_power_csv(power_text("2009-06-01", "2011-05-31"))
    wf = w.season_features(daily, "X", [2009, 2010])
    panel = pd.DataFrame({"district": "X", "year0": [2009, 2009, 2010, 2010], "season": ["Kharif", "Rabi", "Whole Year", "Kharif"], "v": range(4)})
    j = w.join_weather(panel, wf)
    assert set(j["season"]) == {"Kharif", "Rabi", "Whole Year"} and len(j) == 4                          # 'Whole Year' gets the annual aggregate
    late = pd.DataFrame({"district": "X", "year0": [2011], "season": ["Kharif"], "v": [9]})
    assert w.join_weather(late, wf).empty                                                              # no weather for that season: row dropped, not imputed
    part = w.season_features(daily[daily["date"] <= "2010-08-31"], "X", [2010])                         # Kharif 2010 only 92 of 153 days
    assert w.join_weather(panel[panel.year0 == 2010], part).empty                                      # incomplete seasons are dropped by min_days_share


def test_n_days_counts_only_valid_rainfall_days():
    import numpy as np
    import pandas as pd

    from cropdss import weather as w
    dates = pd.date_range("2010-06-01", "2010-10-31")
    rain = np.full(len(dates), 2.0)
    rain[:50] = np.nan                                                          # 50 days POWER marked missing (-999)
    daily = pd.DataFrame({"date": dates, "rain_mm": rain})
    k = w.season_features(daily, "D", [2010]).query("season_class == 'Kharif'").iloc[0]
    assert k["n_days"] == len(dates) - 50
    assert w.join_weather(pd.DataFrame({"district": ["D"], "year0": [2010], "season": ["Kharif"]}), w.season_features(daily, "D", [2010]), min_days_share=0.9).empty
