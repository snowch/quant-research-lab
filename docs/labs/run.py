"""Run Quant Research Lab investigations with Python 3.10+."""

import argparse
import math

from false_discovery import run_experiment
from finance import bonds_lab, hedging_lab, options_lab, portfolio_lab
from foundations import probability_lab, returns_lab
from research import backtest_lab, capstone_lab, forecast_lab

LABS = {
    1: returns_lab,
    2: probability_lab,
    4: bonds_lab,
    5: portfolio_lab,
    6: options_lab,
    7: hedging_lab,
    8: forecast_lab,
    9: backtest_lab,
}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("module", type=int, choices=range(1, 11))
    parser.add_argument("--seed", type=int)
    parser.add_argument("--trials", type=int, default=500, help="Module 3: independent markets")
    parser.add_argument("--candidates", type=int, default=100, help="Module 3: candidates per market")
    parser.add_argument("--correlation", type=float, default=0, help="Module 3: correlation of candidates")
    parser.add_argument("--paths", type=int, default=250, help="Module 10: independent market paths")
    parser.add_argument("--window", type=int, default=10, help="Module 10: volatility lookback days")
    parser.add_argument("--interval", type=int, default=3, help="Module 10: hedge rebalance days")
    parser.add_argument("--cost-rate", type=float, default=0.001, help="Module 10: proportional trade cost")
    parser.add_argument("--phase", choices=("development", "holdout"), default="development")
    parser.add_argument("--csv", help="Module 10: output path for paired results")
    args = parser.parse_args(argv)
    seed = args.seed if args.seed is not None else 42

    if args.module == 3:
        if min(args.trials, args.candidates) < 1 or not 0 <= args.correlation <= 1:
            parser.error("Use positive trial and candidate counts and a correlation from 0 to 1")
        run_experiment(seed, args.trials, args.candidates, 40, args.correlation)
    elif args.module == 10:
        if args.phase == "holdout" and args.seed is None:
            parser.error("Supply your reserved --seed to run the holdout")
        if args.paths < 2 or not 1 <= args.window < 60 or not 1 <= args.interval <= 60:
            parser.error("Use at least 2 paths, a window from 1 to 59, and an interval from 1 to 60")
        if not math.isfinite(args.cost_rate) or args.cost_rate < 0:
            parser.error("Cost rate must be finite and nonnegative")
        capstone_lab(seed, args.paths, args.window, args.interval, args.cost_rate, args.phase, args.csv)
    else:
        LABS[args.module](seed)


if __name__ == "__main__":
    main()
