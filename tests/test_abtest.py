import numpy as np
import pytest
from scipy.stats import chi2_contingency

from abtest import analysis, cli, data, stats
from abtest.config import ExperimentConfig


def test_sample_size_matches_reference():
    n = stats.sample_size_per_group(0.10, 0.01)
    assert 14_700 <= n <= 14_800


def test_sample_size_rejects_zero_effect():
    with pytest.raises(ValueError):
        stats.sample_size_per_group(0.10, 0)


def test_z_test_matches_chi_square():
    result = stats.proportion_test(100, 1000, 130, 1000)
    reference = chi2_contingency([[100, 900], [130, 870]], correction=False)
    assert result["p_value"] == pytest.approx(reference.pvalue)
    assert result["diff"] == pytest.approx(0.03)


def test_srm_detects_broken_split():
    assert stats.srm_test(5000, 5050) > 0.05
    assert stats.srm_test(5000, 5600) < 0.001


def test_holm_keeps_input_order():
    assert stats.holm_correction([0.04, 0.01, 0.03]) == pytest.approx([0.06, 0.03, 0.06])


def test_false_positive_rate_in_aa_tests():
    rng = np.random.default_rng(1)
    hits = 0
    for _ in range(2000):
        x_c, x_t = rng.binomial(5000, 0.10, size=2)
        hits += stats.proportion_test(x_c, 5000, x_t, 5000)["p_value"] < 0.05
    assert 0.035 < hits / 2000 < 0.065


def test_validation_rejects_duplicate_users():
    df = data.simulate(n_users=100)
    df.loc[1, "user_id"] = df.loc[0, "user_id"]
    with pytest.raises(ValueError, match="Duplicate"):
        data.validate(df)


def test_small_experiment_keeps_running():
    results = analysis.analyze(data.simulate(n_users=2000))
    assert results["decision"].startswith("KEEP RUNNING")


@pytest.mark.parametrize(
    ("srm_p", "p_value", "diff", "aov_low", "expected"),
    [
        (0.0001, 0.01, 0.01, 0.0, "INVALID"),
        (0.5, 0.20, 0.01, 0.0, "DO NOT SHIP"),
        (0.5, 0.01, -0.01, 0.0, "DO NOT SHIP"),
        (0.5, 0.01, 0.01, -5.0, "HOLD"),
        (0.5, 0.01, 0.01, -0.5, "SHIP"),
    ],
)
def test_decision_rule(srm_p, p_value, diff, aov_low, expected):
    results = {
        "srm_p_value": srm_p,
        "n_control": 20_000,
        "n_treatment": 20_000,
        "required_n": 15_000,
        "conversion": {"p_value": p_value, "diff": diff},
        "aov": {"ci_low": aov_low, "control": 50.0},
    }
    assert analysis.decide(results, ExperimentConfig()).startswith(expected)


def test_cli_end_to_end(tmp_path):
    csv = tmp_path / "data.csv"
    cli.main(["simulate", "--users", "3000", "--out", str(csv)])
    cli.main(["analyze", "--data", str(csv), "--out", str(tmp_path / "out")])
    assert (tmp_path / "out" / "report.md").exists()
    assert (tmp_path / "out" / "conversion.png").exists()
