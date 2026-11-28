"""Owner: take profit at 80% of each trade's target (A: always; B: only when another position is already open at
entry). Same entries, same stops, new exits on the real M1 path (stop checked first inside a candle). Day rule on.
Chosen / +Both / Robust, quality hours, true data, real fills, 0.01. Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.basket2 as B2, research.micro3_reentry as MR, research.micro3_zone as Z
h, l, sp, idx, n = B2.h, B2.l, B2.sp, B2.idx, B2.n
Y = sys.argv[1]
S, E = ('2026-01-01', '2026-11-26') if Y == '2026' else ('2025-02-01', '2025-08-01')
EAZ = [(pd.Timestamp(x[0]), x[3], x[4], abs(x[5] - x[4]), abs(x[5] - x[4]) / 2) for x in MR.EAZ]
MZ7 = [(x[0], x[1], x[2], x[3], x[4], x[5], x[6]) for x in Z.micro_zone(per=3, g_rsi=32, detail=True)]
V = dict(B2.VERS)
V['Robust'] = EAZ + B2.main_list() + B2.MZd + B2.DBl + B2.m3_list(MZ7 + MR.DB)
DAYS = pd.bdate_range(S, pd.Timestamp(E) - pd.Timedelta(days=1))

def sim(t, d, e, tgt, risk, f):
    u = idx.get_loc(t); stop = e - d * risk; T = e + d * f * tgt
    for s0 in range(u + 1, n, 2880):
        hh, ll, ss = h[s0:s0 + 2880], l[s0:s0 + 2880], sp[s0:s0 + 2880]
        hs = (ll <= stop) if d == 1 else (hh + ss >= stop); ht = (hh >= T) if d == 1 else (ll + ss <= T)
        a = np.argmax(hs) if hs.any() else 10**9; b = np.argmax(ht) if ht.any() else 10**9
        if a < 10**9 or b < 10**9:
            return idx[s0 + min(a, b)], (-risk if a <= b else f * tgt)
    return idx[n - 1], 0.0

def run(X, mode):
    X = sorted(x for x in X if S <= str(x[0]) < E)
    base = [(x[0],) + sim(*x, 1.0) for x in X]                        # normal exits, to know what is open
    out = []
    for x, b0 in zip(X, base):
        f = 1.0
        if mode == 'A': f = 0.8
        if mode == 'B' and any(q[0] < x[0] < q[1] for q in base if q is not b0): f = 0.8
        ex, p = (b0[1], b0[2]) if f == 1.0 else sim(*x, f)
        out.append((x[0], ex, p))
    kept = []; day = None
    for e, ex, p in sorted(out):
        if day != e.date(): day, taken, neg = e.date(), [], False
        c = sum(q[2] for q in taken if q[1] <= e)
        if c < 0: neg = True
        if c >= 20 or (neg and c >= 0): continue
        taken.append((e, ex, p)); kept.append((e, ex, p))
    s = pd.Series([q[2] for q in kept], index=[q[1] for q in kept]).sort_index()
    d = s.groupby(s.index.normalize()).sum().reindex(DAYS, fill_value=0); w = d.resample('W').sum()
    eq = s.cumsum().to_numpy(); mb = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
    return {'Profit': round(s.sum()), 'Win %': round(100 * (s > 0).mean()), 'Green d %': round(100 * (d > 0).mean()),
            'Green wk %': round(100 * (w > 0).mean()), 'Worst d': round(d.min()), 'Min bal': round(mb)}

if __name__ == '__main__':
    for v, X in V.items():
        print(Y, v); print(pd.DataFrame({'normal (100%)': run(X, None), '80% always': run(X, 'A'), '80% if >1 open': run(X, 'B')}).T.to_string(), flush=True)
