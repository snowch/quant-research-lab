"""Forecast evaluation, execution timing, and paired hedge research."""

import csv
import math
import random
from statistics import mean, stdev

from finance import call_price_delta, hedge_path, loss_tail, market_path
from foundations import regress


def variance_forecasts(returns, window, training_days):
    """Yield target index and three forecasts using only earlier observations."""
    squared = [value ** 2 for value in returns]
    baseline = mean(squared[:training_days])
    for target in range(training_days, len(returns)):
        yield target, (
            baseline,
            mean(squared[target - window:target]),
            mean(squared[:target]),
        )


def forecast_lab(seed):
    days = 160
    prices = market_path(seed, days, initial_vol=0.12, shifted_vol=0.38)
    returns = [math.log(b / a) for a, b in zip(prices, prices[1:])]
    rng = random.Random(seed)
    factor = [rng.gauss(0, 0.01) for _ in range(40)]
    asset = [1.2 * value + rng.gauss(0, 0.004) for value in factor]
    intercept, beta = regress(factor, asset)
    print(f"Synthetic factor fit: intercept {intercept:+.4f}, beta {beta:.3f}")
    for window in (5, 20):
        calm, stressed = [], []
        for target, forecasts in variance_forecasts(returns, window, training_days=40):
            error = tuple((prediction - returns[target] ** 2) ** 2 for prediction in forecasts)
            bucket = calm if target < days // 2 else stressed
            bucket.append(error)
        for label, errors in (("calm", calm), ("stress", stressed)):
            values = ", ".join(f"{mean(series):.3e}" for series in zip(*errors))
            print(f"Window {window:>2} {label:>6}: MSE (fixed, rolling, expanding) {values}")


def execute(prices, delay, cost_per_share):
    """A signal from a rising close requests one share; all other targets are flat."""
    position = 0
    gross = 0.0
    volume = 0
    trace = []
    last = len(prices) - 1
    for day, price in enumerate(prices):
        if day:
            gross += position * (price - prices[day - 1])
        origin = day - delay
        target = int(0 < origin and prices[origin] > prices[origin - 1])
        if day == last:
            target = 0  # Liquidate on the final close.
        fill = target - position
        volume += abs(fill)
        position = target
        trace.append((day, origin if origin > 0 and day != last else None, fill, position,
                      gross - volume * cost_per_share))
    return trace, gross, volume


def backtest_lab(_seed):
    prices = [100, 102, 103, 104, 106, 106, 105, 104, 103, 104, 105, 106]
    for delay in (0, 1, 2):
        trace, gross, volume = execute(prices, delay, 0.10)
        print(f"Close delay {delay}: gross {gross:+.2f}, traded {volume}, net {trace[-1][-1]:+.2f}")
        if gross > 0 and volume:
            print(f"  Break-even charge per share traded: {gross / volume:.2f}")
        if delay == 1:
            print("  day   signal day   fill   position   net P&L")
            for day, origin, fill, position, net in trace:
                print(f"  {day:>3} {str(origin):>12} {fill:>6} {position:>10} {net:>9.2f}")


def trailing_volatility(history, window, starting_vol):
    if len(history) <= window:
        return starting_vol
    marks = history[-window - 1:]
    returns = [math.log(b / a) for a, b in zip(marks, marks[1:])]
    return max(0.03, math.sqrt(252 * mean(value ** 2 for value in returns)))


def paired_study(seed, paths, window, interval, cost_rate):
    """Compare policies on the same paths, premium, strike, and cost model."""
    seed_stream = random.Random(seed)
    days, strike, rate, starting_vol = 60, 100, 0.02, 0.20
    premium, _ = call_price_delta(100, strike, rate, starting_vol, days / 252)
    rows = []
    for path_number in range(1, paths + 1):
        path_seed = seed_stream.getrandbits(64)
        path = market_path(path_seed, days, starting_vol, shifted_vol=0.36)
        fixed_pnl, fixed_cost = hedge_path(
            path, strike, rate, premium, lambda _history: starting_vol, interval, cost_rate
        )
        adaptive_pnl, adaptive_cost = hedge_path(
            path, strike, rate, premium,
            lambda history: trailing_volatility(history, window, starting_vol),
            interval, cost_rate
        )
        rows.append((path_number, path_seed, fixed_pnl, adaptive_pnl, fixed_cost, adaptive_cost))
    return rows


def capstone_lab(seed, paths, window, interval, cost_rate, phase, output):
    rows = paired_study(seed, paths, window, interval, cost_rate)
    differences = [abs(fixed) - abs(adaptive) for _, _, fixed, adaptive, _, _ in rows]
    improvement = mean(differences)
    margin = 1.96 * stdev(differences) / math.sqrt(paths)
    print(f"{phase.capitalize()} configuration: seed {seed}, paths {paths}, window {window}, "
          f"interval {interval}, proportional cost {cost_rate:.4f}")
    print(f"Fixed minus adaptive absolute P&L: {improvement:+.3f} per option")
    print(f"Approximate paired 95% interval: [{improvement - margin:+.3f}, {improvement + margin:+.3f}]")
    for label, pnl_column, cost_column in (("Fixed", 2, 4), ("Adaptive", 3, 5)):
        _, es = loss_tail([-row[pnl_column] for row in rows])
        print(f"{label:>8}: mean P&L {mean(row[pnl_column] for row in rows):+.3f}, "
              f"worst-5% expected loss {es:.3f}, mean cost {mean(row[cost_column] for row in rows):.3f}")
    if output:
        with open(output, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["path", "path_seed", "fixed_pnl", "adaptive_pnl", "fixed_cost", "adaptive_cost"])
            writer.writerows(rows)
        print(f"Paired results written to {output}")
