"""Shared constants (single source of truth; previously duplicated in three modules)."""

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

# Physically impossible values: a counterfactual must never leave these. Copied from KG-Hybrid/src/inference/input_schema.py (HARD_BOUNDS), the
# legacy input validator; units: N, P, K as in the Kaggle table, temperature deg C, humidity % relative, rainfall mm.
HARD_BOUNDS = {
    "N": (0.0, 1000.0), "P": (0.0, 1000.0), "K": (0.0, 1000.0), "temperature": (-20.0, 60.0),
    "humidity": (0.0, 100.0), "ph": (0.0, 14.0), "rainfall": (0.0, 5000.0),
}
