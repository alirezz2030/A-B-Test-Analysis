"""Experiment design. Fix these values BEFORE looking at any results."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ExperimentConfig:
    alpha: float = 0.05
    power: float = 0.80
    baseline_rate: float = 0.10
    mde_abs: float = 0.01  # smallest conversion lift worth detecting (1 point)
    expected_split: float = 0.5  # share of users in treatment
    srm_alpha: float = 0.001
    aov_margin: float = 0.03  # guardrail: tolerated relative drop in order value
