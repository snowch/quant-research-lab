"""Attribute a small curve move to the cash-flow dates.

For each rate bucket, move just that rate and record the signed price
difference for a one-basis-point increase. Multiply the price differences
by the bucket shocks to get a first-order estimate. Check against the
full repricing on the shocked curve.
"""

from finance import bond_price

cashflows = [(1, 4), (2, 4), (3, 104)]
rates = [0.03, 0.04, 0.05]
base = bond_price(cashflows, rates)
basis_point = 0.0001
sensitivities = []
for bucket in range(len(rates)):
    bumped = rates.copy()
    bumped[bucket] += basis_point
    sensitivities.append(bond_price(cashflows, bumped) - base)

shocks_bp = [10, 0, -5]
approximation = sum(sensitivity * shock for sensitivity, shock in zip(sensitivities, shocks_bp))
shocked = [rate + shock * basis_point for rate, shock in zip(rates, shocks_bp)]
exact = bond_price(cashflows, shocked) - base
print(f"Signed change per bp by bucket: {[round(value, 5) for value in sensitivities]}")
print(f"Twist: approximate {approximation:+.4f}, exact {exact:+.4f}")

# Multiply every shock by ten and explain why the gap grows.
