"""Synthetic data generation, loading and validation."""

from pathlib import Path

import numpy as np
import pandas as pd

VARIANTS = ("control", "treatment")
COLUMNS = ["user_id", "variant", "device", "converted", "revenue"]


def simulate(
    n_users: int = 30_000,
    control_rate: float = 0.10,
    treatment_rate: float = 0.112,
    seed: int = 42,
) -> pd.DataFrame:
    """Simulate one row per user. Mobile converts a bit less than desktop."""
    rng = np.random.default_rng(seed)
    variant = np.where(rng.random(n_users) < 0.5, "treatment", "control")
    device = np.where(rng.random(n_users) < 0.6, "mobile", "desktop")
    rate = np.where(variant == "treatment", treatment_rate, control_rate)
    # Offsets average to zero across the 60/40 device mix.
    rate = rate + np.where(device == "mobile", -0.008, 0.012)
    converted = (rng.random(n_users) < rate).astype(int)
    order_value = rng.lognormal(mean=np.log(50), sigma=0.5, size=n_users)
    return pd.DataFrame(
        {
            "user_id": np.arange(1, n_users + 1),
            "variant": variant,
            "device": device,
            "converted": converted,
            "revenue": np.round(converted * order_value, 2),
        }
    )


def validate(df: pd.DataFrame) -> pd.DataFrame:
    """Raise ValueError if the data cannot be analysed safely."""
    missing = set(COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    if df[COLUMNS].isna().any().any():
        raise ValueError("Data contains missing values")
    if df["user_id"].duplicated().any():
        raise ValueError("Duplicate user_id: expected exactly one row per user")
    if set(df["variant"]) != set(VARIANTS):
        raise ValueError(f"variant must contain both and only {VARIANTS}")
    if not df["converted"].isin([0, 1]).all():
        raise ValueError("converted must be 0 or 1")
    if (df["revenue"] < 0).any():
        raise ValueError("revenue cannot be negative")
    if ((df["converted"] == 0) & (df["revenue"] > 0)).any():
        raise ValueError("Non-converters cannot have revenue")
    return df


def load(path: str | Path) -> pd.DataFrame:
    return validate(pd.read_csv(path))
