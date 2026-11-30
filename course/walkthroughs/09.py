"""Trace a delayed fill and the last close.

A rising close on day one creates a target for day two. Reconcile when
this target becomes inventory and which return it earns. There is a
charge at entry and another at terminal liquidation.
"""

from math import isclose
from research import execute

prices = [100, 102, 105, 104]
trace, gross, volume = execute(prices, delay=1, cost_per_share=0.10)
for day, signal_day, fill, shares, net in trace:
    print(f"day {day}, signal day {signal_day}, fill {fill:+}, shares {shares}, P&L {net:+.2f}")

assert trace[1][2] == 0           # Day one has a signal but no fill.
assert trace[2][1:4] == (1, 1, 1)  # Day two fills day one's target.
assert gross == -1 and volume == 2
assert isclose(trace[-1][-1], -1.20)

# Repeat at delay 0 as a timing sensitivity. Identify the price change
# earned at zero delay that the one-close delayed fill cannot capture.
