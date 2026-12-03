"""
data_preprocessing.py
---------------------
Data collection and preprocessing for the Employee Attrition Analysis project.

Responsibilities (Methodology steps 1, 2 & 4 from the project brief):
  1. Data Collection      -> load_data()
  2. Data Preprocessing   -> clean_data(), encode & scale via build_preprocessor()
  4. Feature Selection    -> drop non-informative / leakage-prone columns

Dataset: IBM HR Analytics Employee Attrition (1,470 employees, 35 columns).
Target : Attrition  (Yes = employee leaves, No = employee stays).
"""

from __future__ import annotations

import os
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder

# --------------------------------------------------------------------------- #
# Paths
# --------------------------------------------------------------------------- #
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(PROJECT_ROOT, "data", "HR-Employee-Attrition.csv")

TARGET = "Attrition"

# Columns that carry no predictive signal:
#   - EmployeeCount, StandardHours, Over18 : single constant value for every row
#   - EmployeeNumber                       : a unique ID, not a real feature
DROP_COLUMNS = ["EmployeeCount", "StandardHours", "Over18", "EmployeeNumber"]


# --------------------------------------------------------------------------- #
# 1. Data Collection
# --------------------------------------------------------------------------- #
def load_data(path: str = DATA_PATH) -> pd.DataFrame:
    """Load the raw IBM HR Attrition dataset into a DataFrame."""
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Dataset not found at {path}. "
            "Expected data/HR-Employee-Attrition.csv in the project."
        )
    # utf-8-sig strips the BOM some exports of this file carry.
    df = pd.read_csv(path, encoding="utf-8-sig")
    return df


# --------------------------------------------------------------------------- #
# 2. Data Preprocessing
# --------------------------------------------------------------------------- #
def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Drop non-informative columns and standardise the target to 0/1.

    Returns a copy; the original DataFrame is left untouched.
    """
    df = df.copy()

    # Remove constant / identifier columns if present.
    to_drop = [c for c in DROP_COLUMNS if c in df.columns]
    df = df.drop(columns=to_drop)

    # Map the target to a numeric label:  Yes -> 1 (leaves), No -> 0 (stays).
    df[TARGET] = df[TARGET].map({"Yes": 1, "No": 0}).astype(int)

    return df


def split_features_target(df: pd.DataFrame):
    """Separate the feature matrix X from the target vector y."""
    y = df[TARGET]
    X = df.drop(columns=[TARGET])
    return X, y


def column_types(X: pd.DataFrame):
    """Return (numeric_columns, categorical_columns) lists.

    Numeric = anything scikit-learn can scale directly; everything else
    (text / string / object dtypes) is treated as categorical.
    """
    numeric = X.select_dtypes(include="number").columns.tolist()
    categorical = [c for c in X.columns if c not in numeric]
    return numeric, categorical


def build_preprocessor(X: pd.DataFrame) -> ColumnTransformer:
    """Build a ColumnTransformer that scales numeric and one-hot encodes
    categorical columns. This is the reusable preprocessing block shared by
    every model pipeline.
    """
    numeric, categorical = column_types(X)

    numeric_tf = Pipeline(steps=[("scaler", StandardScaler())])
    categorical_tf = Pipeline(
        steps=[("onehot", OneHotEncoder(handle_unknown="ignore"))]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_tf, numeric),
            ("cat", categorical_tf, categorical),
        ]
    )
    return preprocessor


def get_clean_dataset(path: str = DATA_PATH):
    """Convenience: load + clean + split in one call."""
    df = clean_data(load_data(path))
    X, y = split_features_target(df)
    return df, X, y


if __name__ == "__main__":
    df = load_data()
    print(f"Raw dataset loaded: {df.shape[0]} rows x {df.shape[1]} columns")
    clean = clean_data(df)
    X, y = split_features_target(clean)
    num, cat = column_types(X)
    print(f"After cleaning   : {clean.shape[0]} rows x {clean.shape[1]} columns")
    print(f"Numeric features : {len(num)}")
    print(f"Categorical feats: {len(cat)}")
    print(f"Attrition rate   : {y.mean() * 100:.1f}% ({int(y.sum())} of {len(y)})")
