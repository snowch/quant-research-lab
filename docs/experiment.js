/* Original fixture for the multiple-testing demonstration. */
"use strict";

function randomFrom(seed) {
  let state = seed >>> 0;
  return () => {
    state = (Math.imul(1664525, state) + 1013904223) >>> 0;
    return (state + 0.5) / 4294967296;
  };
}

function runNullSearch(seed, candidates, correlation, trials) {
  const uniform = randomFrom(seed);
  const normal = () => Math.sqrt(-2 * Math.log(uniform())) * Math.cos(2 * Math.PI * uniform());
  const sharedWeight = Math.sqrt(correlation);
  const independentWeight = Math.sqrt(1 - correlation);
  const cutoff = 1.95996398454;
  let trainingHits = 0;
  let holdoutHits = 0;

  for (let trial = 0; trial < trials; trial++) {
    const shared = sharedWeight * normal();
    let winner = 0;
    for (let candidate = 0; candidate < candidates; candidate++) {
      const score = shared + independentWeight * normal();
      if (Math.abs(score) > Math.abs(winner)) winner = score;
    }
    const holdout = Math.sign(winner) * normal();
    if (Math.abs(winner) >= cutoff) trainingHits++;
    if (Math.abs(holdout) >= cutoff) holdoutHits++;
  }
  return {trainingHits, holdoutHits};
}

const experiment = document.querySelector("#experiment");
experiment?.addEventListener("submit", (event) => {
  event.preventDefault();
  const trials = 1000;
  const candidates = experiment.elements.candidates.valueAsNumber;
  const correlation = experiment.elements.correlation.valueAsNumber;
  const seed = experiment.elements.seed.valueAsNumber;
  const {trainingHits, holdoutHits} = runNullSearch(seed, candidates, correlation, trials);
  const percent = (fraction) => `${(100 * fraction).toFixed(1)}%`;
  const independent = percent(1 - 0.95 ** candidates);
  document.querySelector("#experiment-result").textContent =
    `Training rejected in ${percent(trainingHits / trials)} of trials. Holdout rejected in ${percent(holdoutHits / trials)}. Independent-test training reference: ${independent}.`;
});
