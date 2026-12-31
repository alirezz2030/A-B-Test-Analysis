"""Command line interface: abtest {plan,simulate,analyze}."""

import argparse
from pathlib import Path

from . import analysis, data, report, stats
from .config import ExperimentConfig


def main(argv: list[str] | None = None) -> None:
    cfg = ExperimentConfig()
    parser = argparse.ArgumentParser(prog="abtest", description="Checkout A/B test toolkit")
    sub = parser.add_subparsers(dest="command", required=True)

    plan = sub.add_parser("plan", help="required sample size")
    plan.add_argument("--baseline", type=float, default=cfg.baseline_rate)
    plan.add_argument("--mde", type=float, default=cfg.mde_abs)

    sim = sub.add_parser("simulate", help="create synthetic data")
    sim.add_argument("--users", type=int, default=30_000)
    sim.add_argument("--seed", type=int, default=42)
    sim.add_argument("--out", default="data/experiment.csv")

    ana = sub.add_parser("analyze", help="analyse a CSV and write a report")
    ana.add_argument("--data", default="data/experiment.csv")
    ana.add_argument("--out", default="outputs")

    args = parser.parse_args(argv)
    if args.command == "plan":
        n = stats.sample_size_per_group(args.baseline, args.mde, cfg.alpha, cfg.power)
        print(f"Users needed per group: {n:,} (total {2 * n:,})")
    elif args.command == "simulate":
        path = Path(args.out)
        path.parent.mkdir(parents=True, exist_ok=True)
        data.simulate(n_users=args.users, seed=args.seed).to_csv(path, index=False)
        print(f"Wrote {args.users:,} users to {path}")
    else:
        results = analysis.analyze(data.load(args.data), cfg)
        report.save(results, args.out)
        print(results["decision"])
        print(f"Report saved to {Path(args.out) / 'report.md'}")


if __name__ == "__main__":
    main()
