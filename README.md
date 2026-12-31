# Checkout Redesign A/B Test

An end-to-end A/B test analysis in Python: planning, validation, statistics, a decision rule and a report.

> **The data is synthetic.** It is simulated with a known true effect so the method can be checked.

## The experiment

| Item | Choice |
|---|---|
| Question | Does the new checkout raise conversion? |
| Unit of randomisation | User, 50/50 split |
| Primary metric | Conversion rate |
| Guardrail | Average order value, tolerated drop 3% |
| Secondary | Revenue per user |
| Significance / power | 5% two-sided / 80% |
| Baseline / minimum detectable effect | 10% / +1 point |
| Sample size | 14,751 users per group |

## Result

**HOLD.** Conversion rose from 10.11% to 10.90% (p = 0.026), but the order-value
interval still allows a drop of more than 3%.

![Conversion by variant](docs/conversion.png)

Full output: [docs/example_report.md](docs/example_report.md)

### Lesson: size the guardrail too

The sample size was planned for conversion only. Order value is measured on buyers
alone (about 1,500 to 1,600 per group), so its interval is too wide for a 3% margin.
With the simulated spread of order values, 80% power to pass that guardrail when there
is no real drop needs roughly 5,000 buyers per group, or about 47,000 users per group.
In a real experiment, settle this before launch. Do not loosen the margin afterwards.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"

abtest plan --baseline 0.10 --mde 0.01
abtest simulate
abtest analyze                   # writes outputs/report.md and conversion.png
pytest
```

## Your own data

`abtest analyze --data my_data.csv` expects one row per user:

| Column | Meaning |
|---|---|
| `user_id` | Unique id |
| `variant` | `control` or `treatment` |
| `device` | Segment, for example `mobile` or `desktop` |
| `converted` | 0 or 1 |
| `revenue` | Order value, 0 if not converted |

Set your design in `src/abtest/config.py` before looking at results.

## Method

1. **Validation:** duplicates, missing values, impossible rows.
2. **Sample ratio mismatch:** chi-square test on the split, flagged below p = 0.001.
3. **Conversion:** two-proportion z-test with a 95% interval.
4. **Revenue and order value:** Welch's t-test.
5. **Bayesian check:** Beta(1, 1) prior. Informative only, not part of the decision.
6. **Segments:** by device, Holm-adjusted, exploratory.

Decision order: split mismatch, sample size, significance and direction, then guardrail.

## Limitations

- Fixed-horizon test. Stopping early on a low p-value inflates false positives.
- No variance reduction (such as CUPED) or sequential testing.
- Order value compares buyers only, a group the treatment itself can change.
- Novelty and day-of-week effects are not modelled.

## Project layout

```
src/abtest/   config, data, stats, analysis, report, cli
tests/        unit, A/A simulation and end-to-end tests
docs/         example report and chart
.github/      CI: lint, test, run the pipeline
```

## License

MIT
