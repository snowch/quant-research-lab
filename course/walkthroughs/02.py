"""Compute the exact reference before simulating.

With a copy event, the two assets share one fair outcome. Otherwise they
use two independent outcomes. Follow the branches separately and add the
loss probabilities. Compare this reference with sampling error.
"""

from math import sqrt
from foundations import coin_losses

copy_probability = 0.6
loss_if_copied = 1 / 2
loss_if_independent = 1 / 4
exact = copy_probability * loss_if_copied + (1 - copy_probability) * loss_if_independent

trials = 2500
observed, fixture_exact, _ = coin_losses(42, trials, copy_probability)
standard_error = sqrt(exact * (1 - exact) / trials)
assert abs(exact - fixture_exact) < 1e-12
print(f"Observed {observed:.3%}; exact {exact:.3%}; standard error {standard_error:.3%}")
print(f"Observed discrepancy is {(observed - exact) / standard_error:+.2f} standard errors.")

# Try a second seed. The discrepancy should vary. Dividing by the
# standard error gives both runs a comparable sampling-noise scale.
