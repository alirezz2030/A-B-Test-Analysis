"""Runs the pre-registered analysis and applies the decision rule."""

import pandas as pd

from . import stats
from .config import ExperimentConfig
from .data import validate


def _conversion(df: pd.DataFrame, alpha: float) -> tuple[dict, tuple[int, int, int, int]]:
    c = df.loc[df["variant"] == "control", "converted"]
    t = df.loc[df["variant"] == "treatment", "converted"]
    counts = (int(c.sum()), len(c), int(t.sum()), len(t))
    return stats.proportion_test(*counts, alpha=alpha), counts


def decide(results: dict, cfg: ExperimentConfig) -> str:
    """Order matters: validity first, then sample size, effect and guardrail."""
    if results["srm_p_value"] < cfg.srm_alpha:
        return "INVALID: sample ratio mismatch, fix assignment before reading results"
    if min(results["n_control"], results["n_treatment"]) < results["required_n"]:
        return "KEEP RUNNING: planned sample size not reached"
    conv = results["conversion"]
    if conv["p_value"] >= cfg.alpha:
        return "DO NOT SHIP: no statistically significant change in conversion"
    if conv["diff"] < 0:
        return "DO NOT SHIP: treatment lowers conversion"
    aov = results["aov"]
    if aov["ci_low"] / aov["control"] < -cfg.aov_margin:
        return "HOLD: conversion is up, but a harmful drop in order value is not ruled out"
    return "SHIP: conversion is up and the order value guardrail passed"


def analyze(df: pd.DataFrame, cfg: ExperimentConfig | None = None) -> dict:
    cfg = cfg or ExperimentConfig()
    validate(df)
    conversion, counts = _conversion(df, cfg.alpha)
    control = df[df["variant"] == "control"]
    treatment = df[df["variant"] == "treatment"]

    segments = []
    for name, group in df.groupby("device"):
        if group["variant"].nunique() == 2:
            segments.append({"segment": name, **_conversion(group, cfg.alpha)[0]})
    adjusted = stats.holm_correction([s["p_value"] for s in segments])
    for segment, p_adj in zip(segments, adjusted, strict=True):
        segment["p_adjusted"] = p_adj

    results = {
        "n_control": len(control),
        "n_treatment": len(treatment),
        "required_n": stats.sample_size_per_group(
            cfg.baseline_rate, cfg.mde_abs, cfg.alpha, cfg.power
        ),
        "srm_p_value": stats.srm_test(len(control), len(treatment), cfg.expected_split),
        "conversion": conversion,
        "revenue_per_user": stats.welch_test(control["revenue"], treatment["revenue"], cfg.alpha),
        "aov": stats.welch_test(
            control.loc[control["converted"] == 1, "revenue"],
            treatment.loc[treatment["converted"] == 1, "revenue"],
            cfg.alpha,
        ),
        "bayesian": stats.bayesian_proportion(*counts),
        "segments": segments,
    }
    results["decision"] = decide(results, cfg)
    return results
