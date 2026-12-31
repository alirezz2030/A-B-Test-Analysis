"""Statistical tests. Every 'diff' is treatment minus control."""

import math

import numpy as np
from scipy import stats


def sample_size_per_group(
    baseline: float, mde_abs: float, alpha: float = 0.05, power: float = 0.80
) -> int:
    """Users per group for a two-sided two-proportion z-test."""
    if not 0 < baseline < 1 or not 0 < baseline + mde_abs < 1 or mde_abs == 0:
        raise ValueError("Rates must be in (0, 1) and mde_abs must be non-zero")
    p1, p2 = baseline, baseline + mde_abs
    pooled = (p1 + p2) / 2
    z_a = stats.norm.ppf(1 - alpha / 2)
    z_b = stats.norm.ppf(power)
    num = z_a * math.sqrt(2 * pooled * (1 - pooled)) + z_b * math.sqrt(
        p1 * (1 - p1) + p2 * (1 - p2)
    )
    return math.ceil((num / mde_abs) ** 2)


def srm_test(n_control: int, n_treatment: int, expected_treatment: float = 0.5) -> float:
    """Sample Ratio Mismatch: p-value of the observed split vs the planned one."""
    total = n_control + n_treatment
    expected = [total * (1 - expected_treatment), total * expected_treatment]
    return float(stats.chisquare([n_control, n_treatment], expected).pvalue)


def proportion_test(x_c: int, n_c: int, x_t: int, n_t: int, alpha: float = 0.05) -> dict:
    """Pooled z-test for the p-value, unpooled (Wald) interval for the difference."""
    p_c, p_t = x_c / n_c, x_t / n_t
    diff = p_t - p_c
    pooled = (x_c + x_t) / (n_c + n_t)
    se_pooled = math.sqrt(pooled * (1 - pooled) * (1 / n_c + 1 / n_t))
    p_value = 1.0 if se_pooled == 0 else 2 * stats.norm.sf(abs(diff / se_pooled))
    se = math.sqrt(p_c * (1 - p_c) / n_c + p_t * (1 - p_t) / n_t)
    half = stats.norm.ppf(1 - alpha / 2) * se
    return {
        "control": p_c,
        "treatment": p_t,
        "diff": diff,
        "relative_lift": diff / p_c if p_c else float("nan"),
        "ci_low": diff - half,
        "ci_high": diff + half,
        "p_value": float(p_value),
    }


def welch_test(control: np.ndarray, treatment: np.ndarray, alpha: float = 0.05) -> dict:
    """Welch's t-test for a difference in means (unequal variances)."""
    control = np.asarray(control, dtype=float)
    treatment = np.asarray(treatment, dtype=float)
    mean_c, mean_t = control.mean(), treatment.mean()
    result = stats.ttest_ind(treatment, control, equal_var=False)
    ci = result.confidence_interval(1 - alpha)
    return {
        "control": float(mean_c),
        "treatment": float(mean_t),
        "diff": float(mean_t - mean_c),
        "relative_lift": float((mean_t - mean_c) / mean_c),
        "ci_low": float(ci.low),
        "ci_high": float(ci.high),
        "p_value": float(result.pvalue),
    }


def bayesian_proportion(
    x_c: int, n_c: int, x_t: int, n_t: int, draws: int = 200_000, seed: int = 0
) -> dict:
    """Beta-Binomial model with a uniform Beta(1, 1) prior."""
    rng = np.random.default_rng(seed)
    post_c = rng.beta(1 + x_c, 1 + n_c - x_c, draws)
    post_t = rng.beta(1 + x_t, 1 + n_t - x_t, draws)
    return {
        "prob_treatment_better": float((post_t > post_c).mean()),
        "expected_loss_if_ship": float(np.maximum(post_c - post_t, 0).mean()),
    }


def holm_correction(p_values: list[float]) -> list[float]:
    """Holm-Bonferroni adjusted p-values, returned in the input order."""
    m = len(p_values)
    order = np.argsort(p_values)
    adjusted = [0.0] * m
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, min(1.0, (m - rank) * p_values[idx]))
        adjusted[idx] = running
    return adjusted
