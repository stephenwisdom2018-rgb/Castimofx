"""Owner (29 Nov): a trade can be +$800 on screen and come back to a loss. Test locking profit per trade:
 lock A/K : once the trade has been +$A (price move, $ at 0.01), move its stop to entry + $K
 trail A/G: once +$A, stop follows the best price at $G behind it
The new stop starts on the candle AFTER the level is reached; it is checked before the target inside a candle.
Same entries, stops, targets otherwise. Day rule on. Chosen / +Both / Robust, quality hours, true data, 0.01.
Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.tp80 as T
h, l, sp, idx, n = T.h, T.l, T.sp, T.idx, T.n

def one(t, d, e, tgt, risk, A=None, K=None, G=None):
    ex, p = T.sim(t, d, e, tgt, risk, 1.0)
    if A is None: return ex, p
    u = idx.get_loc(t) + 1; w = idx.get_loc(ex) + 1
    if w <= u: return ex, p
    hh, ll, ss = h[u:w], l[u:w], sp[u:w]
    fav = (hh - e) if d == 1 else (e - ll - ss)          # best profit inside each candle
    adv = (ll - e) if d == 1 else (e - hh - ss)          # worst profit inside each candle
    peak = np.r_[-1e9, np.maximum.accumulate(fav)[:-1]]  # best profit before this candle
    on = peak >= A
    lvl = np.full(len(fav), -risk, float)
    if K is not None: lvl[on] = K
    if G is not None: lvl[on] = np.maximum(peak[on] - G, -risk)
    hit = on & (adv <= lvl)
    if hit.any():
        i = int(np.argmax(hit)); return idx[u + i], float(lvl[i])
    return ex, p

def run(X, **kw):
    X = sorted(x for x in X if T.S <= str(x[0]) < T.E)
    out = [(x[0],) + one(*x, **kw) for x in X]
    kept = []; day = None
    for e, ex, p in sorted(out):
        if day != e.date(): day, taken, neg = e.date(), [], False
        cl = sum(q[2] for q in taken if q[1] <= e)
        if cl < 0: neg = True
        if cl >= 20 or (neg and cl >= 0): continue
        taken.append((e, ex, p)); kept.append((e, ex, p))
    s = pd.Series([q[2] for q in kept], index=[q[1] for q in kept]).sort_index()
    d = s.groupby(s.index.normalize()).sum().reindex(T.DAYS, fill_value=0)
    eq = s.cumsum().to_numpy(); mb = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
    return {'Profit': round(s.sum()), 'Win %': round(100 * (s > 0).mean()), 'Worst d': round(d.min()), 'Min bal': round(mb)}

RULES = {'normal': {}, 'lock 20/10': dict(A=20, K=10), 'lock 30/15': dict(A=30, K=15), 'lock 40/25': dict(A=40, K=25),
         'lock 15/5': dict(A=15, K=5), 'trail 20/15': dict(A=20, G=15), 'trail 30/20': dict(A=30, G=20)}
if __name__ == '__main__':
    for v in ('Chosen', '+Both', 'Robust'):
        X = T.V[v]
        print(T.Y, v); print(pd.DataFrame({k: run(X, **kw) for k, kw in RULES.items()}).T.to_string(), flush=True)
