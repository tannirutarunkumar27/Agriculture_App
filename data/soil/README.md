# Modelled soil covariates for 55 districts (Kerala 14, Tamil Nadu 32, Manipur 9)

`soilgrids_districts.csv` was written by `scripts/download_soilgrids_districts.py` from the ISRIC SoilGrids 2.0 web service (`rest.isric.org`).
SoilGrids is released by ISRIC under CC BY 4.0; cite Poggio et al. (2021), SOIL 7, 217-240 (not re-verified in this session).

What the numbers are
* A machine-learning map at 250 m, **modelled, not measured**. Each value is the depth-weighted mean of the 0-5 and 5-15 cm layers (topsoil, 0-15 cm).
* `ph_h2o` pH in water; `total_n_g_kg` **total** nitrogen (g/kg), which is not the plant-available N that a Soil Health Card reports (alkaline-permanganate N, kg/ha);
  `soc_g_kg` soil organic carbon; `clay_pct`, `sand_pct` percent.
* **No phosphorus or potassium.** No source reachable from the build environment provides measured available N, P, K for these districts (docs/49, docs/51).
* The coordinate is an APPROXIMATE district-headquarters position (unverified). In 41 of the 55 districts that pixel is masked (water or built-up) and the value is the
  median of the nearest unmasked pixels on a 0.05 or 0.10 degree ring; `sample_note` says which. A point value is not a district average and soils vary within a district.
* Static per district: it cannot explain year-to-year yield change, only differences between districts, which lagged yields already encode.
