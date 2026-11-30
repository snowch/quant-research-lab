"""Audit forecasts by changing information that arrives too late.

Start with a fixed baseline from three values, and compare a two-value
rolling window with an expanding window. Change the target index and
everything after it, then verify that the first forecast is identical.
"""

from research import variance_forecasts

values = [0.01, -0.03, 0.02, 0.05, -0.01]
altered = values[:3] + [0.50, -0.40]

original_rows = list(variance_forecasts(values, window=2, training_days=3))
altered_rows = list(variance_forecasts(altered, window=2, training_days=3))
assert original_rows[0] == altered_rows[0]

target, forecasts = original_rows[0]
fixed, rolling, expanding = forecasts
print(f"Forecast for index {target}: fixed {fixed:.6f}, rolling {rolling:.6f}, expanding {expanding:.6f}")
print(f"Rolling squared error with original target: {(rolling - values[target] ** 2) ** 2:.3e}")
print(f"Rolling squared error with altered target: {(rolling - altered[target] ** 2) ** 2:.3e}")

# The next forecast may change because the earlier target has by then
# become observable. Identify the earliest row allowed to change.
