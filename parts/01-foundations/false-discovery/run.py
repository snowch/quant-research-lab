"""Search for candidate signals in a synthetic market with no predictability."""

import argparse
import math
import random
from statistics import NormalDist

ALPHA = 0.05
CRITICAL_Z = NormalDist().inv_cdf(1 - ALPHA / 2)


def score_candidates(rng, candidates, days, correlation):
    """Return one z-score per candidate, conditional on the realised returns."""
    return_signs = [rng.choice((-1, 1)) for _ in range(days)]
    shared_path = [rng.gauss(0, 1) for _ in range(days)]
    scale = math.sqrt(days)
    shared_score = sum(sign * shock for sign, shock in zip(return_signs, shared_path)) / scale
    shared_weight = math.sqrt(correlation)
    independent_weight = math.sqrt(1 - correlation)

    scores = []
    for _ in range(candidates):
        independent_score = sum(sign * rng.gauss(0, 1) for sign in return_signs) / scale
        scores.append(shared_weight * shared_score + independent_weight * independent_score)
    return scores


def run_experiment(seed, trials, candidates, days, correlation):
    rng = random.Random(seed)
    training_hits = 0
    holdout_hits = 0
    holdout_same_direction_hits = 0

    for trial in range(trials):
        training = score_candidates(rng, candidates, days, correlation)
        winner = max(range(candidates), key=lambda index: abs(training[index]))
        direction = math.copysign(1, training[winner])
        # Only the selected candidate gets scored on fresh data.
        holdout = direction * score_candidates(rng, 1, days, correlation)[0]

        training_hits += abs(training[winner]) >= CRITICAL_Z
        holdout_hits += abs(holdout) >= CRITICAL_Z
        holdout_same_direction_hits += holdout >= CRITICAL_Z

        if trial == 0:
            print(f"First trial: candidate {winner + 1}, training |z| {abs(training[winner]):.2f}, "
                  f"holdout z in selected direction {holdout:.2f}")

    independent_reference = 1 - (1 - ALPHA) ** candidates
    print(f"Independent-test reference: {independent_reference:.1%}")
    print(f"Training: at least one significant candidate: {training_hits}/{trials} "
          f"({training_hits / trials:.1%})")
    print(f"Holdout: selected candidate significant in either direction: {holdout_hits}/{trials} "
          f"({holdout_hits / trials:.1%})")
    print(f"Holdout: selected candidate significant in the training direction: "
          f"{holdout_same_direction_hits}/{trials} ({holdout_same_direction_hits / trials:.1%})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--trials", type=int, default=500)
    parser.add_argument("--candidates", type=int, default=100)
    parser.add_argument("--days", type=int, default=40, help="Observations in each split")
    parser.add_argument("--correlation", type=float, default=0,
                        help="Pairwise correlation between candidate signals, from 0 to 1")
    args = parser.parse_args()
    if min(args.trials, args.candidates, args.days) < 1:
        parser.error("trials, candidates, and days must all be positive")
    if not 0 <= args.correlation <= 1:
        parser.error("correlation must be between 0 and 1")

    run_experiment(**vars(args))


if __name__ == "__main__":
    main()
