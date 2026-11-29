"""Cash accounting, exact probability, and estimation for Parts I–III."""

import math
import random
from statistics import mean


def ledger(marks, trades, fee, starting_cash=100.0):
    """Each mark is also the execution price for that row's trade."""
    if len(marks) != len(trades):
        raise ValueError("Provide one trade quantity per mark")
    cash = starting_cash
    position = 0
    peak = starting_cash
    rows = []
    for mark, quantity in zip(marks, trades):
        cash -= quantity * mark + (fee if quantity else 0)
        position += quantity
        equity = cash + position * mark
        peak = max(peak, equity)
        rows.append((cash, position, equity, 1 - equity / peak))
    return rows


def coin_losses(seed, trials, copy_probability):
    """With the given probability, copy A's outcome to B."""
    rng = random.Random(seed)
    losses = 0
    for _ in range(trials):
        first = rng.choice((-1, 1))
        second = first if rng.random() < copy_probability else rng.choice((-1, 1))
        losses += first + second < 0
    exact = (1 + copy_probability) / 4
    return losses / trials, exact, math.sqrt(exact * (1 - exact) / trials)


def regress(x, y):
    """Fit an intercept and slope to paired observations."""
    x_mean, y_mean = mean(x), mean(y)
    denominator = sum((value - x_mean) ** 2 for value in x)
    slope = sum((a - x_mean) * (b - y_mean) for a, b in zip(x, y)) / denominator
    return y_mean - slope * x_mean, slope


def returns_lab(_seed):
    print("Day  Cash  Shares  Equity  Drawdown")
    for day, (cash, position, equity, drawdown) in enumerate(
        ledger([10, 12, 9, 11], [2, -1, 0, -1], 1), start=1
    ):
        print(f"{day:>3}  {cash:>4.0f}  {position:>6}  {equity:>6.0f}  {drawdown:>8.2%}")


def probability_lab(seed):
    print("Copy probability  Trials    Observed    Exact      Standard error")
    for copy_probability in (0.0, 0.5, 1.0):
        for trials in (100, 1_000, 10_000):
            observed, exact, error = coin_losses(seed, trials, copy_probability)
            print(f"{copy_probability:>16.1f}  {trials:>6}  {observed:>10.2%}  "
                  f"{exact:>7.2%}  {error:>17.2%}")
