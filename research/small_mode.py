"""Owner (29 Nov): small account mode = leg trades only (research/leg_trades.py p3, 1 step, target $10, stop cap $3),
one trade at a time. Fixed 0.01 months, and growth with the owner's lot plan: 0.01 below $1,000, then +0.01 for every
$500 more (lot = 0.01 x floor(balance / 500), min 0.01). Closed trades. Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.day_stop as DS, research.reentry_v2 as RV, research.leg_trades as LT, research.ten_dollar as TD
import research.m5_rsi_reentry as MR5

def small():
    L = []
    for fi in range(len(RV.prep)): L += LT.legs(fi, 'p3', 1, 10, 3)
    return TD.one_at_a_time([(pd.Timestamp(a), pd.Timestamp(b), float(p)) for a, b, p in L if DS.S <= str(a) < DS.E])

def grow(X, start, per=500.0):
    b = start; low = b; peak = b; dd = 0; mo = {}
    for e, ex, p in sorted(X, key=lambda q: q[1]):
        u = max(1, int(b // per)); b += p * u
        peak = max(peak, b); dd = max(dd, peak - b); low = min(low, b)
        mo[ex.strftime('%Y-%m')] = round(b)
    return dict(end=round(b), low=round(low), maxdd=round(dd), lot_end=max(1, int(b // per)) / 100, month_end=mo)

if __name__ == '__main__':
    X = small(); a = MR5.stats(X)
    print(DS.Y, 'FIXED', a, flush=True)
    for st in (160, 500, 1000):
        print(DS.Y, 'GROW', st, grow(X, st), flush=True)
