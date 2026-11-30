"""Verify the pricing implementation against a replicating account.

Use explicit share and cash payments to price a one-step call by hand.
Then run the supplied no-dividend tree using the same up and down
multipliers. For a one-year step, exp(volatility) is the up multiplier.
"""

from math import exp, isclose, log
from finance import tree_option

spot, strike, rate = 100, 102, 0.03
up = 1.20
down = 1 / up
payoff_up = max(spot * up - strike, 0)
payoff_down = max(spot * down - strike, 0)
shares = (payoff_up - payoff_down) / (spot * up - spot * down)
cash = (payoff_down - shares * spot * down) / exp(rate)

assert isclose(shares * spot * up + cash * exp(rate), payoff_up)
assert isclose(shares * spot * down + cash * exp(rate), payoff_down, abs_tol=1e-12)
replication = shares * spot + cash
tree = tree_option(spot, strike, rate, log(up), 1, 1)
assert isclose(replication, tree)
print(f"Shares {shares:.4f}; cash {cash:.4f}; price {tree:.4f}")

# Raise the strike above the up node. Predict the new share, cash and
# option values before running the same assertions.
