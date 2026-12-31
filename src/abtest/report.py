"""Markdown report and chart."""

from pathlib import Path

import matplotlib
from scipy.stats import norm

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def to_markdown(r: dict) -> str:
    conv, rpu, aov, bayes = r["conversion"], r["revenue_per_user"], r["aov"], r["bayesian"]
    lines = [
        "# A/B Test Report: Checkout Redesign",
        "",
        f"**Decision: {r['decision']}**",
        "",
        "## Health checks",
        "",
        f"- Users: control {r['n_control']:,}, treatment {r['n_treatment']:,}",
        f"- Required per group: {r['required_n']:,}",
        f"- Sample ratio mismatch p-value: {r['srm_p_value']:.3f}",
        "",
        "## Metrics",
        "",
        "| Metric | Control | Treatment | Lift | 95% CI of difference | p-value |",
        "|---|---|---|---|---|---|",
        f"| Conversion (primary) | {conv['control']:.2%} | {conv['treatment']:.2%} "
        f"| {conv['relative_lift']:+.1%} | {conv['ci_low'] * 100:+.2f} to "
        f"{conv['ci_high'] * 100:+.2f} points | {conv['p_value']:.4f} |",
    ]
    for label, m in (("Revenue per user", rpu), ("Order value (guardrail)", aov)):
        lines.append(
            f"| {label} | {m['control']:.2f} | {m['treatment']:.2f} | {m['relative_lift']:+.1%} "
            f"| {m['ci_low']:+.2f} to {m['ci_high']:+.2f} | {m['p_value']:.4f} |"
        )
    lines += [
        "",
        "## Bayesian view of conversion",
        "",
        f"- P(treatment beats control): {bayes['prob_treatment_better']:.2%}",
        f"- Expected loss if shipped: {bayes['expected_loss_if_ship'] * 100:.4f} points",
        "",
        "## Segments (exploratory, Holm-adjusted)",
        "",
        "| Device | Control | Treatment | Lift | Adjusted p-value |",
        "|---|---|---|---|---|",
    ]
    lines += [
        f"| {s['segment']} | {s['control']:.2%} | {s['treatment']:.2%} "
        f"| {s['relative_lift']:+.1%} | {s['p_adjusted']:.4f} |"
        for s in r["segments"]
    ]
    return "\n".join(lines) + "\n"


def plot_conversion(r: dict, path: Path) -> None:
    conv = r["conversion"]
    rates = [conv["control"], conv["treatment"]]
    sizes = [r["n_control"], r["n_treatment"]]
    z = norm.ppf(0.975)
    errors = [z * (p * (1 - p) / n) ** 0.5 for p, n in zip(rates, sizes, strict=True)]

    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(
        ["Control", "Treatment"],
        [p * 100 for p in rates],
        yerr=[e * 100 for e in errors],
        capsize=8,
        color=["#8a8f98", "#2a6fdb"],
    )
    ax.bar_label(bars, labels=[f"{p:.2%}" for p in rates], label_type="center", color="white")
    ax.set_ylabel("Conversion rate (%)")
    ax.set_title("Conversion by variant (95% CI)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def save(r: dict, out_dir: str | Path) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.md").write_text(to_markdown(r), encoding="utf-8")
    plot_conversion(r, out / "conversion.png")
