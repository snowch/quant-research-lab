"""Recompute the headline result from the lab's raw paired CSV.

First run: python3 run.py 10 --phase development --csv development.csv
Then run this snippet in the same directory. It uses only the recorded
P&L values. A second calculation independent of model code is useful
when checking a research report or a column sign.
"""

import csv
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

with Path("development.csv").open(newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

fixed = [abs(float(row["fixed_pnl"])) for row in rows]
adaptive = [abs(float(row["adaptive_pnl"])) for row in rows]
difference = [a - b for a, b in zip(fixed, adaptive)]
average = mean(difference)
se = stdev(difference) / sqrt(len(difference))
print(f"{len(difference)} pairs; fixed minus adaptive {average:+.3f}")
print(f"Approximate 95% interval: [{average - 1.96 * se:+.3f}, {average + 1.96 * se:+.3f}]")

# Confirm that the estimate and interval match the development run.
# For a reserved comparison, read the frozen holdout CSV instead.
