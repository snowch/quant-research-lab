"""Trace a short-option hedge whose delta is set once.

The first share purchase uses the initial delta. With a two-day option
and a rebalance interval longer than its life, the next stock trade is
the final liquidation. This makes it possible to reconcile every cash
movement independently of the loop in the starter.
"""

from math import isclose
from finance import call_price_delta, hedge_path

path = [100, 98, 105]
strike, rate, volatility, fee = 100, 0, 0.25, 0.001
premium, delta = call_price_delta(path[0], strike, rate, volatility, 2 / 252)
initial_cost = delta * path[0] * fee
exit_cost = delta * path[-1] * fee
cash = premium - delta * path[0] - initial_cost
expected = cash + delta * path[-1] - exit_cost - max(path[-1] - strike, 0)
pnl, cost = hedge_path(path, strike, rate, premium, lambda _history: volatility, 3, fee)
assert isclose(pnl, expected)
assert isclose(cost, initial_cost + exit_cost)
print(f"Opening delta {delta:.4f}; funded cash {cash:.4f}; terminal P&L {pnl:+.4f}")

# Rebalance on day one as well. Add the day-one cash flow to the hand
# check and calculate the exit trade using the new share position.
