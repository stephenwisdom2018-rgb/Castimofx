"""Owner (29 Nov): can a $10 STANDARD account trade the bot at 0.01? Small-stop engines, one trade at a time:
leg trades (tp $3/$5/$10, stop cap $2/$3/$5) and M5 3-green (stop cap $5/$8/$10, 3R/5R, no overlap, no re-entry).
A $10 account is started on every Monday of the year; it is ruined when the balance falls below $3 (too small for the
margin of 0.01 gold). Reports: starts that survive to the end, median end balance, profit from 1 Jan.
Closed trades only (open losses make it worse). Arg: 2026 or 2025."""
import sys, itertools
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.day_stop as DS, research.reentry_v2 as RV, research.leg_trades as LT, research.m5_three as T

def one_at_a_time(X):
    out = []; busy = None
    for e, ex, p in sorted(X):
        if busy is not None and e <= busy: continue
        out.append((e, ex, p)); busy = ex
    return out

def survive(X, start=10.0, ruin=3.0):
    X = sorted(X, key=lambda q: q[1]); res = []
    for m in pd.date_range(DS.S, DS.E, freq='W-MON'):
        b = start; dead = False; low = b
        for e, ex, p in X:
            if e < m: continue
            b += p; low = min(low, b)
            if b < ruin: dead = True; break
        res.append((not dead, b if not dead else 0, low))
    alive = [r for r in res if r[0]]
    return dict(starts=len(res), survive=len(alive), median_end=round(float(np.median([r[1] for r in res]))),
                jan_end=round(res[0][1]), jan_low=round(res[0][2], 1))

if __name__ == '__main__':
    for tp, cap in itertools.product((3, 5, 10), (2, 3, 5)):
        L = []
        for fi in range(len(RV.prep)): L += LT.legs(fi, 'p3', 1, tp, cap)
        L = one_at_a_time([(pd.Timestamp(a), pd.Timestamp(b), float(p)) for a, b, p in L if DS.S <= str(a) < DS.E])
        s = pd.Series([q[2] for q in L])
        print(DS.Y, f'legs tp{tp} cap{cap}', dict(P=round(s.sum()), n=len(s), W=round(100 * (s > 0).mean())), survive(L), flush=True)
    for cap, rr in itertools.product((5, 8, 10), (3, 5)):
        G = one_at_a_time(T.trades(30, '3g', 'above', 68, rr, cap))
        s = pd.Series([q[2] for q in G])
        print(DS.Y, f'3green cap{cap} rr{rr}', dict(P=round(s.sum()), n=len(s), W=round(100 * (s > 0).mean())), survive(G), flush=True)

def need(X, ruin=3.0):
    """Smallest start balance that survives from EVERY Monday (worst drop from any start, closed trades)."""
    s = pd.Series([q[2] for q in sorted(X, key=lambda q: q[1])]).cumsum().to_numpy()
    worst = (np.maximum.accumulate(np.r_[0, s])[:-1] - s).max() if len(s) else 0
    return round(float(worst) + ruin)
