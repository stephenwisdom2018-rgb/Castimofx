"""Owner: when 2+ trades are open, look at their COMBINED profit vs their combined target ($).
 reach k   : close all open trades when combined profit >= k x combined target
 trail a/b : once combined profit reached a x target, close all if it falls back to b x target
Checked at each M1 close; each trade's own stop / target still work inside the candle (stop first).
Day rule on. Chosen / +Both / Robust, quality hours, true data, real fills, 0.01. Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.tp80 as T
h, l, sp, idx, n = T.h, T.l, T.sp, T.idx, T.n
c = T.B2.c

def portfolio(X, reach=None, arm=None, back=None):
    X = sorted(x for x in X if T.S <= str(x[0]) < T.E)
    starts = {}
    for k, x in enumerate(X): starts.setdefault(idx.get_loc(x[0]), []).append(k)
    order = sorted(starts); res = {}; open_ = []; peak = 0.0
    oi = 0; v = order[0] if order else n
    while v < n and (oi < len(order) or open_):
        if not open_ and oi < len(order) and order[oi] > v: v = order[oi]
        while oi < len(order) and order[oi] == v:
            for k in starts[v]:
                t, d, e, tgt, risk = X[k]; open_.append([k, d, e, e - d * risk, e + d * tgt, tgt, v])
            oi += 1
        keep = []
        for p in open_:
            k, d, e, st, tp, tgt, v0 = p
            if v > v0:
                if (l[v] <= st) if d == 1 else (h[v] + sp[v] >= st): res[k] = (idx[v], (st - e) * d); continue
                if (h[v] >= tp) if d == 1 else (l[v] + sp[v] <= tp): res[k] = (idx[v], tgt); continue
            keep.append(p)
        open_ = keep
        if len(open_) >= 2:
            fl = sum(((c[v] - p[2]) * p[1] - (sp[v] if p[1] == -1 else 0)) for p in open_); tg = sum(p[5] for p in open_)
            r = fl / tg; peak = max(peak, r)
            if (reach and r >= reach) or (arm and peak >= arm and r <= back):
                for p in open_: res[p[0]] = (idx[v], (c[v] - p[2]) * p[1] - (sp[v] if p[1] == -1 else 0))
                open_ = []; peak = 0.0
        else:
            peak = 0.0
        v += 1
    out = [(X[k][0],) + res[k] for k in res]
    kept = []; day = None
    for e, ex, p in sorted(out):
        if day != e.date(): day, taken, neg = e.date(), [], False
        cl = sum(q[2] for q in taken if q[1] <= e)
        if cl < 0: neg = True
        if cl >= 20 or (neg and cl >= 0): continue
        taken.append((e, ex, p)); kept.append((e, ex, p))
    s = pd.Series([q[2] for q in kept], index=[q[1] for q in kept]).sort_index()
    d = s.groupby(s.index.normalize()).sum().reindex(T.DAYS, fill_value=0); w = d.resample('W').sum()
    eq = s.cumsum().to_numpy(); mb = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
    return {'Profit': round(s.sum()), 'Win %': round(100 * (s > 0).mean()), 'Green d %': round(100 * (d > 0).mean()),
            'Green wk %': round(100 * (w > 0).mean()), 'Worst d': round(d.min()), 'Min bal': round(mb)}

RULES = {'normal': {}, 'reach 80%': dict(reach=0.8), 'reach 70%': dict(reach=0.7),
         'hit 90% -> close 80%': dict(arm=0.9, back=0.8), 'hit 90% -> close 70%': dict(arm=0.9, back=0.7),
         'hit 80% -> close 70%': dict(arm=0.8, back=0.7)}
if __name__ == '__main__':
    for v, X in T.V.items():
        print(T.Y, v); print(pd.DataFrame({k: portfolio(X, **kw) for k, kw in RULES.items()}).T.to_string(), flush=True)
