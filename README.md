# Quant Research Lab

Hands-on quantitative finance and systematic trading research in Python. Start with a calculation you can check, build a model, and test how its conclusions change with the assumptions or the data.

## Course roadmap

| Part | Focus | What you'll build |
| --- | --- | --- |
| I. Quantitative Foundations | Returns, P&L, probability, simulation, and statistical inference | A reconciled trading ledger and a study of how signal searches produce false discoveries |
| II. Quantitative Finance | Rates, fixed income, portfolio risk, option pricing, and hedging | A bond-risk calculator, a portfolio stress test, and an option pricer with a tested hedge |
| III. Systematic Trading Research | Time series, signals, backtesting, and execution | A walk-forward forecast and a backtest with timing and transaction-cost checks |
| IV. Integrated Research Project | Research design, reproducibility, and model comparison | A held-out experiment and a short research memo on whether a volatility forecast improves a hedge |

[Open the course](https://snowch.github.io/quant-research-lab/) or read the [syllabus](SYLLABUS.md). The course includes 60 core lessons, six optional primer lessons, and ten runnable Python labs. Each lesson includes a derivation or implementation walkthrough, a worked example, a quick check, and an independent practice problem with a worked solution.

Clone this repository or download the lab pack from the course site. With Python 3.10 or newer, run an investigation from the repository root:

```sh
python3 docs/labs/run.py 1
python3 docs/labs/run.py 3 --candidates 100 --correlation 0.8
python3 docs/labs/run.py 10 --phase development --csv development.csv
```

A browser experiment is also available in [Part I](https://snowch.github.io/quant-research-lab/01-foundations.html#lab-3). The other module investigations use Python in a local terminal.

## Learning format

The syllabus uses a suggested 12-week sequence. Pace depends on how much practice and implementation work you need. Start with basic algebra and the ability to read a short Python function. An optional primer introduces the notation and Python skills used in the labs. Follow the parts in order, or use the stated prerequisites to enter at Part II or III.

Each lab starts with a prediction and a small case you can verify independently. Run the starter, inspect the result, change an assumption, and apply the method to a fresh case. Each module lab specifies a baseline, a controlled investigation, and a submission with checks. Each part ends with an artifact you can rerun and explain.

## Materials and provenance

The syllabus, lessons, worked examples, assessments, site code, and lab code were written for this repository. All market and experiment data are synthetic. The course site uses system fonts and no external assets or JavaScript dependencies. The Python labs use only the standard library. Future lessons should document the origin of their code, data, and assets. Before incorporating outside material, record its source, rights holder, licence or permission, and any attribution and redistribution requirements.

## Maintain the course

The source lessons are grouped by part under [course/](course/). The detailed teaching and lab instructions are in [course/teaching/](course/teaching/), and the worked lab code is in [course/walkthroughs/](course/walkthroughs/). Edit the source files, then run `python3 scripts/build_course.py` to regenerate the static pages and Python lab pack. Run `python3 scripts/build_course.py --check` to verify the published files match their sources. GitHub Pages serves the contents of `docs/`.
