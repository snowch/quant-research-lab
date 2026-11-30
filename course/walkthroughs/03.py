"""Freeze the winner and apply a family-wise threshold.

Use separate generators for training and holdout for this single trial.
Repeat the entire pair of draws to estimate frequencies. Testing a new
set of candidates on the second draw would repeat the selection.
"""

import math
import random
from statistics import NormalDist
from false_discovery import score_candidates

candidates = 100
alpha = 0.05
training = score_candidates(random.Random(42), candidates, 40, 0)
winner = max(range(candidates), key=lambda i: abs(training[i]))
direction = math.copysign(1, training[winner])
adjusted_cutoff = NormalDist().inv_cdf(1 - alpha / (2 * candidates))
single_test_cutoff = NormalDist().inv_cdf(1 - alpha / 2)

holdout_score = direction * score_candidates(random.Random(57), 1, 40, 0)[0]
print(f"Winner {winner + 1}: training |z| {abs(training[winner]):.2f}")
print(f"Training family-wise cutoff: {adjusted_cutoff:.2f}")
print(f"Holdout {holdout_score:+.2f}, two-sided cutoff ±{single_test_cutoff:.2f}")

# With dependence, adjust only the training generator here. Each selected
# holdout candidate still has the same marginal null distribution.
