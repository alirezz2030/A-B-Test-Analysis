# A/B Test Report: Checkout Redesign

**Decision: HOLD: conversion is up, but a harmful drop in order value is not ruled out**

## Health checks

- Users: control 15,079, treatment 14,921
- Required per group: 14,751
- Sample ratio mismatch p-value: 0.362

## Metrics

| Metric | Control | Treatment | Lift | 95% CI of difference | p-value |
|---|---|---|---|---|---|
| Conversion (primary) | 10.11% | 10.90% | +7.8% | +0.10 to +1.48 points | 0.0255 |
| Revenue per user | 5.77 | 6.13 | +6.2% | -0.09 to +0.81 | 0.1212 |
| Order value (guardrail) | 57.08 | 56.21 | -1.5% | -2.97 to +1.22 | 0.4132 |

## Bayesian view of conversion

- P(treatment beats control): 98.73%
- Expected loss if shipped: 0.0016 points

## Segments (exploratory, Holm-adjusted)

| Device | Control | Treatment | Lift | Adjusted p-value |
|---|---|---|---|---|
| desktop | 10.98% | 12.20% | +11.1% | 0.0720 |
| mobile | 9.51% | 10.04% | +5.6% | 0.2281 |
