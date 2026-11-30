"""Decompose equity change into market movement and fill costs.

A trade has two effects: the old inventory earns the mark move, then the
new fill incurs its cost. Measure both before looking at the equation
printed by the script. Here execution always takes place at the mark.
"""

cash, shares, mark = 100, 0, 10
for new_mark, fill in [(10, 2), (12, -1), (9, 0), (11, -1)]:
    before = cash + shares * mark
    market_pnl = shares * (new_mark - mark)

    fee = 1 if fill else 0
    cash -= fill * new_mark + fee
    shares += fill
    after = cash + shares * new_mark
    assert after - before == market_pnl - fee

    print(f"{before:3} + {market_pnl:2} market - {fee} fees = {after:3}")
    mark = new_mark

# Replace the day-three mark with 7. Watch the P&L shift between days
# while terminal equity stays at 100. Then inspect the drawdown from 102.
