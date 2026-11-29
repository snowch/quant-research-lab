# Quant Research Lab syllabus

The course teaches quantitative finance and systematic trading research through four parts. Pricing asks what a claim is worth under a model. Forecasting asks what future observations are plausible given today's information. Trading and hedging ask whether acting on those estimates improves outcomes after costs.

## Optional primer

| Chapter | Lessons |
| --- | --- |
| Python for experiments | Read a Python function and inspect its inputs. Plot a time series and check its timestamps. Reproduce a random experiment from a seed. |
| Maths for models | Use sums, indices, and logarithms. Interpret a slope and a derivative. Calculate a weighted return with vectors and matrices. |

## Part I. Quantitative Foundations

Weeks 1–3. Start here if you can read a short Python function and work with basic algebra.

| Module | Chapter | Lessons |
| --- | --- | --- |
| 1. Returns and P&L | 1.1 From prices to wealth | Calculate simple and log returns. Compound a wealth path. Compare arithmetic and geometric growth. |
| | 1.2 From trades to P&L | Mark positions to market. Reconcile cash, fees, and holdings. Compare paths with drawdown. |
| 2. Probability and simulation | 2.1 Model uncertainty | Define a trial and its outcomes. Calculate conditional probability and expected value. Derive the variance of a dependent two-asset portfolio. |
| | 2.2 Check a Monte Carlo result | Compare simulated and exact answers. Separate outcome variability from sampling error. Estimate a rare loss with a stated precision target. |
| 3. Estimation and false discoveries | 3.1 Estimate a relationship | Derive a least-squares slope. Interpret coefficient uncertainty under stated assumptions. Compare effect size with the cost of acting. |
| | 3.2 Search and validate | Derive the false-positive probability for independent tests. Repeat the experiment with dependent candidates. Freeze a selected rule and evaluate it on untouched data. |

**Part project.** Use a tested P&L ledger and a synthetic market to explain how a search can generate an apparent edge. Submit a runnable experiment and a short decision memo.

## Part II. Quantitative Finance

Weeks 4–7. Requires compounding, conditional expectation, basic differentiation, and the ability to validate a Python simulation.

| Module | Chapter | Lessons |
| --- | --- | --- |
| 4. Discounting, bonds, and rate risk | 4.1 Value dated cash flows | Derive discount factors from stated rates. Price a coupon bond. Solve for yield and state its assumptions. |
| | 4.2 Measure rate sensitivity | Estimate DV01 by repricing. Compare duration and convexity approximations with full repricing. Stress the yield curve with parallel and non-parallel shifts. |
| 5. Portfolio construction and tail risk | 5.1 Allocate under constraints | Calculate portfolio variance from a covariance matrix. Derive a two-asset minimum-variance allocation. Compare constrained multi-asset weights against equal weight. |
| | 5.2 Test the downside | Perturb covariance estimates and measure turnover. Estimate value at risk and expected shortfall under a stated convention. Stress volatility, correlation, and liquidity costs together. |
| 6. No-arbitrage and option pricing | 6.1 Price by replication | Draw option payoffs and check put–call parity. Replicate a one-period option. Derive the risk-neutral probability and explain what it prices. |
| | 6.2 Compare numerical pricers | Price an option by backward induction. Estimate its discounted payoff by Monte Carlo. Compare convergence against a Black–Scholes reference under matched assumptions. |
| 7. Hedging and model risk | 7.1 Turn sensitivities into positions | Approximate delta with finite differences. Use gamma to explain curvature. Reconcile a discrete hedge's cash account and funding. |
| | 7.2 Challenge the hedge | Replay identical paths at different rebalancing frequencies. Stress jumps and volatility misspecification. Compare hedge errors and costs across policies. |

**Part project.** Build an option pricer and a fixed-volatility delta hedge. Check a case by hand, then identify when the simulated pricing and hedging results deteriorate.

## Part III. Systematic Trading Research

Weeks 8–9. Requires Part I skills, including return calculations, regression and holdout evaluation. The options material becomes relevant in Part IV.

| Module | Chapter | Lessons |
| --- | --- | --- |
| 8. Time series, factors, and signals | 8.1 Read observations in time order | Contrast price levels and returns. Calculate lagged correlation and inspect rolling volatility. Use a simple factor regression to distinguish exposure from residual behaviour. |
| | 8.2 Evaluate a forecast | Define the target, horizon, and baseline. Compare forecasts with rolling or expanding windows and chronological validation. Report errors across market regimes. |
| 9. Backtesting and execution | 9.1 Build an auditable backtest | Specify when data, signals, and orders become observable. Reconcile fills, positions, and P&L. Plant and catch look-ahead and survivorship errors. |
| | 9.2 Model the cost of trading | Add spread, fees, and delayed fills. Compare gross and net results on identical paths. Find the cost or delay at which the result changes. |

**Part project.** Deliver a walk-forward forecast and backtest with a baseline, a timing test, and a sensitivity analysis for execution costs.

## Part IV. Integrated Research Project

Weeks 10–12. Uses the hedging and out-of-sample evaluation skills from Parts II and III.

| Module | Chapter | Lessons |
| --- | --- | --- |
| 10. Does a volatility forecast improve a hedge? | 10.1 Design and freeze the study | Define a realised-volatility target and write a falsifiable claim. Set a fixed-volatility hedge baseline and agree on losses, costs, and failure criteria. Verify hedge accounting and forecast timing on development paths. |
| | 10.2 Run, interpret, and defend | Run the locked comparison on reserved synthetic paths. Report hedge error, tail losses, and costs, with follow-up analyses labelled as exploratory. Rerun another study or perform a clean-room rerun of your own and defend your decision. |

**Final submission.** Provide the protocol, reproducible code, raw results, and a two-page memo recommending whether to advance, revise, or abandon the hedge rule. Assessment rewards the correctness of the maths and accounting, the credibility of the evaluation, and whether the conclusion follows from the evidence. A well-supported decision to abandon the rule can earn full marks.
