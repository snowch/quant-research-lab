"""Fixed income, portfolio risk, option pricing, and discrete hedging."""

import math
import random
from statistics import NormalDist, covariance, mean, stdev

NORMAL = NormalDist()


def bond_price(cashflows, rates):
    return sum(cash / (1 + rate) ** maturity
               for (maturity, cash), rate in zip(cashflows, rates))


def bond_yield(cashflows, market_price):
    """Use a fixed bracket for the supplied positive-cash-flow exercise."""
    low, high = -0.5, 1.0
    if not bond_price(cashflows, [high] * len(cashflows)) <= market_price <= bond_price(
        cashflows, [low] * len(cashflows)
    ):
        raise ValueError("Market price falls outside this lab's yield bracket")
    for _ in range(60):
        mid = (low + high) / 2
        if bond_price(cashflows, [mid] * len(cashflows)) > market_price:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def bonds_lab(_seed):
    cashflows = [(1, 4), (2, 4), (3, 104)]
    rates = [0.03, 0.04, 0.05]
    price = bond_price(cashflows, rates)
    dv01 = price - bond_price(cashflows, [rate + 0.0001 for rate in rates])
    print(f"Price {price:.4f}; yield {bond_yield(cashflows, price):.3%}; DV01 {dv01:.5f}")
    for label, changes in (
        ("parallel", [0.01, 0.01, 0.01]),
        ("front end", [0.01, 0, 0]),
        ("twist", [0.01, 0, -0.01]),
    ):
        shocked = bond_price(cashflows, [rate + change for rate, change in zip(rates, changes)])
        print(f"{label:>10}: exact price change {shocked - price:+.4f}")
    print(f"Parallel change from DV01 alone: {-100 * dv01:+.4f}")


def variance(weights, matrix):
    return sum(a * b * matrix[i][j] for i, a in enumerate(weights)
               for j, b in enumerate(weights))


def grid_allocation(matrix):
    """Inspect a 5 percentage point grid with no asset above 60%."""
    candidates = (
        (a / 20, b / 20, (20 - a - b) / 20)
        for a in range(13) for b in range(13) if 0 <= 20 - a - b <= 12
    )
    return min(candidates, key=lambda weights: variance(weights, matrix))


def loss_tail(losses, confidence=0.95):
    """Nearest-rank VaR and fractional-boundary empirical expected shortfall."""
    ordered = sorted(losses)
    n = len(ordered)
    var = ordered[math.ceil(n * confidence) - 1]
    tail_size = round(n * (1 - confidence), 12)
    whole = int(tail_size)
    fractional = tail_size - whole
    total = sum(ordered[n - whole:])
    if fractional:
        total += fractional * ordered[n - whole - 1]
    return var, total / tail_size


def portfolio_paths(seed, count, stressed=False):
    rng = random.Random(seed)
    loading = 0.85 if stressed else 0.35
    scale = 2 if stressed else 1
    rows = []
    for _ in range(count):
        common = rng.gauss(0, 1)
        rows.append([
            scale * vol * (loading * common + math.sqrt(1 - loading ** 2) * rng.gauss(0, 1))
            for vol in (0.01, 0.016, 0.022)
        ])
    return rows


def fit_allocation(rows):
    columns = list(zip(*rows))
    return grid_allocation([[covariance(a, b) for b in columns] for a in columns])


def portfolio_lab(seed):
    training = portfolio_paths(seed, 120)
    first, second = fit_allocation(training), fit_allocation(training[-30:])
    print(f"120 days: {first}; 30 days: {second}")
    print(f"Turnover between fits: {sum(abs(a - b) for a, b in zip(first, second)) / 2:.2%}")
    for label, weights in (("120-day fit", first), ("30-day fit", second),
                           ("equal weight", (1 / 3,) * 3)):
        for stressed in (False, True):
            rows = portfolio_paths(seed + 1, 500, stressed)
            liquidation_cost = 0.001 if stressed else 0.0002
            losses = [-sum(a * b for a, b in zip(weights, row)) + liquidation_cost for row in rows]
            var, es = loss_tail(losses)
            print(f"{label:>12}  {'stress' if stressed else 'normal':<6} "
                  f"vol {stdev(losses):.2%}  VaR {var:.2%}  ES {es:.2%}")


def call_price_delta(spot, strike, rate, vol, expiry):
    root_time = math.sqrt(expiry)
    d1 = (math.log(spot / strike) + (rate + vol ** 2 / 2) * expiry) / (vol * root_time)
    d2 = d1 - vol * root_time
    delta = NORMAL.cdf(d1)
    return spot * delta - strike * math.exp(-rate * expiry) * NORMAL.cdf(d2), delta


def tree_option(spot, strike, rate, vol, expiry, steps, put=False):
    dt = expiry / steps
    up = math.exp(vol * math.sqrt(dt))
    down = 1 / up
    growth = math.exp(rate * dt)
    q = (growth - down) / (up - down)
    if not 0 < q < 1:
        raise ValueError("Tree violates the no-arbitrage range at this step size")
    sign = -1 if put else 1
    values = [
        max(sign * (spot * up ** j * down ** (steps - j) - strike), 0)
        for j in range(steps + 1)
    ]
    for _ in range(steps):
        values = [((1 - q) * low + q * high) / growth for low, high in zip(values, values[1:])]
    return values[0]


def simulated_call(seed, spot, strike, rate, vol, expiry, trials):
    rng = random.Random(seed)
    discount = math.exp(-rate * expiry)
    payoffs = []
    for _ in range(trials):
        terminal = spot * math.exp(
            (rate - vol ** 2 / 2) * expiry + vol * math.sqrt(expiry) * rng.gauss(0, 1)
        )
        payoffs.append(discount * max(terminal - strike, 0))
    return mean(payoffs), stdev(payoffs) / math.sqrt(trials)


def options_lab(seed):
    contract = (100, 102, 0.03, 0.24, 0.5)
    spot, strike, rate, _, expiry = contract
    reference, _ = call_price_delta(*contract)
    print(f"Analytical call reference {reference:.4f}")
    for steps in (10, 50, 200):
        call = tree_option(*contract, steps)
        put = tree_option(*contract, steps, put=True)
        residual = (call - put) - (spot - strike * math.exp(-rate * expiry))
        print(f"Tree, {steps:>3} steps: {call:.4f}; parity residual {residual:+.2e}")
    for trials in (1_000, 10_000):
        estimate, error = simulated_call(seed, *contract, trials)
        print(f"Monte Carlo, {trials:>5} paths: {estimate:.4f}; standard error {error:.4f}")


def hedge_path(prices, strike, rate, premium, volatility_at, interval, cost_rate, dt=1 / 252):
    """Return terminal P&L and total nominal transaction costs for a short call."""
    cash = premium
    shares = 0.0
    costs = 0.0
    last = len(prices) - 1
    for day, spot in enumerate(prices):
        if day:
            cash *= math.exp(rate * dt)
        if day == last:
            trade = -shares
        elif day % interval == 0:
            remaining = (last - day) * dt
            _, target = call_price_delta(spot, strike, rate, volatility_at(prices[:day + 1]), remaining)
            trade = target - shares
        else:
            continue
        cost = abs(trade) * spot * cost_rate
        cash -= trade * spot + cost
        shares += trade
        costs += cost
    return cash - max(prices[-1] - strike, 0), costs


def market_path(seed, days, initial_vol=0.2, shifted_vol=None, jump=0.0):
    """Generate a synthetic spot path with a possible midpoint change."""
    rng = random.Random(seed)
    initial_price = 100.0
    prices = [initial_price]
    for day in range(1, days + 1):
        vol = shifted_vol if shifted_vol is not None and day > days // 2 else initial_vol
        change = rng.gauss(0, vol / math.sqrt(252)) - vol ** 2 / (2 * 252)
        if day == days // 2:
            change += jump
        prices.append(prices[-1] * math.exp(change))
    return prices


def hedging_lab(seed):
    days, strike, rate, fixed_vol = 40, 100, 0.02, 0.2
    premium, _ = call_price_delta(100, strike, rate, fixed_vol, days / 252)
    for jump in (0.0, -0.14):
        paths = [market_path(seed + index, days, jump=jump) for index in range(60)]
        for interval in (1, 5):
            outcomes = [
                hedge_path(path, strike, rate, premium, lambda _history: fixed_vol, interval, 0.001)
                for path in paths
            ]
            pnl, costs = zip(*outcomes)
            print(f"Jump {jump:+.0%}, interval {interval}: mean P&L {mean(pnl):+.3f}, "
                  f"mean absolute P&L {mean(map(abs, pnl)):.3f}, mean cost {mean(costs):.3f}")
