"""Compare old and new allocations on the same fresh returns.

Estimate weights on two fitting windows. Keep both allocations fixed
through the evaluation period. Use the same observations to assess their
realised volatility and compare with equal weight.
"""

from statistics import stdev
from finance import fit_allocation, portfolio_paths

training = portfolio_paths(12, 120)
weights_a = fit_allocation(training)
weights_b = fit_allocation(training[-30:])
evaluation = portfolio_paths(89, 500)
turnover = sum(abs(a - b) for a, b in zip(weights_a, weights_b)) / 2
print(f"One-way turnover between fits: {turnover:.1%}")

for name, weights in [("120-day", weights_a), ("30-day", weights_b),
                      ("equal", (1 / 3,) * 3)]:
    returns = [sum(weight * move for weight, move in zip(weights, row)) for row in evaluation]
    print(f"{name}: {weights}, realised daily volatility {stdev(returns):.2%}")

# Fit on the evaluation sample as a deliberate mistake, then compare.
# Why would the resulting risk measure favour a fit that used those rows?
