# Find a signal in a market with no signal

Part I, Chapter 3.2 · Allow about 45–60 minutes · Python 3.10 or later

**Research question.** How often can a search produce a statistically significant result when none of the candidate signals predict returns?

## 1. Predict and calculate

Suppose each of 100 independent tests has a 5% chance of rejecting a true null hypothesis. Calculate the chance that every test passes without a rejection. Take the complement to find the chance that at least one candidate looks significant. Record your answer before running the lab.

In this synthetic market, tomorrow's return is equally likely to be up or down by the same amount. Each candidate position is a standard normal draw, independent of tomorrow's return. A positive position benefits from an up day and a negative position benefits from a down day. Multiplying a standard normal draw by either return sign leaves its distribution unchanged. Across independent days, the sum of these signed draws divided by the square root of the number of days is a standard normal score under the null. This lets you calculate the two-sided threshold directly.

For a hand check, take four position values of 0.5, −1.0, 0.0, and 1.5, with subsequent return signs +1, −1, −1, and +1. The score is (0.5 + 1.0 + 0.0 + 1.5) / 2 = 1.5.

## 2. Run and inspect

From this directory, run:

```sh
python3 run.py
```

Each trial generates a training period, picks the candidate with the largest absolute score, then evaluates that one candidate in a fresh period. The script records the training direction before evaluating the fresh score. The final output reports both holdout rejections in either direction and holdout rejections in the selected direction, using the original two-sided cutoff for both.

Compare the training rejection rate with your prediction. Under the model, the holdout rate in either direction is 5%. The probability of crossing the same cutoff in the training direction is 2.5%. Explain why estimating those rates with a finite number of trials leads to variation.

## 3. Change an assumption

Keep the number of candidates fixed and compare three settings:

```sh
python3 run.py --correlation 0
python3 run.py --correlation 0.8
python3 run.py --correlation 1
```

The shared component makes the candidates move together while leaving each candidate's individual null distribution unchanged. At correlation 1 they make identical predictions. Predict the training rejection rate at that endpoint, then check it. Explain why the independent-test formula is a reference when correlation is nonzero.

## 4. Try a fresh case

Compare 1, 20, and 100 independent candidates. Before each run, write down the expected training and holdout rejection rates. Choose a new seed, record it, and run the comparison. Explain why searching more candidates changes the training result and why evaluating one frozen candidate changes the interpretation.

**Submit** the commands and seed, a table of predicted and observed rates, and a short research note. Explain what you would report if an analyst gave you only the winning training score. State one concern that this independent synthetic holdout leaves open in a market with dependence over time.
