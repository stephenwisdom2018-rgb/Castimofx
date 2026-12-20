"""Owner idea (20 Dec 2026): keep adding trades every $20 retracement, leave them, NO stop loss.
Assumptions (owner did not say): grid lines every $20 (price multiple of 20); price falling to a line
-> BUY there, rising to a line -> SELL there; one buy and one sell per line at a time; each trade
takes profit at the next line ($20). 0.01 lot each ($1 move = $1). Open trades at month end are
shown at their floating value. Ticks per bar: Open, Low/High (Low first on an up bar), Close.
Usage: python research/grid20.py 2026.11
"""
import sys, math
import pandas as pd
sys.path.insert(0, 'research')
from meta_ea_test import load

STEP = 20.0


def run(month, step=STEP):
    df, start = load(month)
    df = df[df.t >= start].reset_index(drop=True)
    buys, sells = {}, {}          # line -> entry
    closed = []; prev = None
    peak = 0.0; maxdd = 0.0; low = 0.0; maxopen = 0; worst_float = 0.0
    for r in df.itertuples():
        spr = r.spread * 0.01
        path = [r.open, r.low, r.high, r.close] if r.close >= r.open else [r.open, r.high, r.low, r.close]
        for px in path:
            if prev is not None:
                # take profits
                for L in [L for L, e in buys.items() if px >= L + step]:
                    closed.append(dict(t=r.t, side='BUY', pnl=L + step - buys.pop(L)))
                for L in [L for L, e in sells.items() if px + spr <= L - step]:
                    closed.append(dict(t=r.t, side='SELL', pnl=sells.pop(L) - (L - step)))
                # lines crossed
                if px < prev:
                    L = math.floor(prev / step) * step
                    if L == prev: L -= step
                    while L >= px:
                        if L not in buys: buys[L] = min(L, prev) + spr if L <= prev else L + spr
                        L -= step
                elif px > prev:
                    L = math.ceil(prev / step) * step
                    if L == prev: L += step
                    while L <= px:
                        if L not in sells: sells[L] = L
                        L += step
            prev = px
            fl = sum(px - e for e in buys.values()) + sum(e - px - spr for e in sells.values())
            eq = sum(c['pnl'] for c in closed) + fl
            peak = max(peak, eq); maxdd = max(maxdd, peak - eq); low = min(low, eq)
            maxopen = max(maxopen, len(buys) + len(sells)); worst_float = min(worst_float, fl)
    c = pd.DataFrame(closed)
    return c, buys, sells, prev, maxdd, low, maxopen, worst_float


if __name__ == '__main__':
    m = sys.argv[1] if len(sys.argv) > 1 else '2026.11'
    c, buys, sells, last, maxdd, low, maxopen, wf = run(m)
    fl = sum(last - e for e in buys.values()) + sum(e - last for e in sells.values())
    c['day'] = c.t.dt.date
    print(c.groupby('day').pnl.agg(['count', 'sum']).to_string())
    print('closed trades', len(c), 'closed profit %.0f' % c.pnl.sum())
    print('still open: %d buys, %d sells, floating %.0f' % (len(buys), len(sells), fl))
    print('net incl. open %.0f' % (c.pnl.sum() + fl))
    print('max open trades', maxopen, 'worst floating %.0f' % wf, 'biggest drop %.0f' % maxdd, 'lowest %.0f' % low)
