"""Owner (29 Nov): close ALL open trades when their combined open profit reaches X% of the balance (start $1,000 +
closed profit). Checked at each M1 close; each trade's own stop / target still work inside the candle (stop first).
each=True: close only the one trade whose own open profit reaches X% of the equity. Day rule on. Chosen / +Both / Robust, quality hours, true data, 0.01. Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.tp80 as T
h, l, sp, idx, n = T.h, T.l, T.sp, T.idx, T.n
c = T.B2.c
START = 1000.0

def portfolio(X, pct=None, each=False):
    X = sorted(x for x in X if T.S <= str(x[0]) < T.E)
    starts = {}
    for k, x in enumerate(X): starts.setdefault(idx.get_loc(x[0]), []).append(k)
    order = sorted(starts); res = {}; open_ = []; bal = START; hits = 0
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
                if (l[v] <= st) if d == 1 else (h[v] + sp[v] >= st): res[k] = (idx[v], (st - e) * d); bal += res[k][1]; continue
                if (h[v] >= tp) if d == 1 else (l[v] + sp[v] <= tp): res[k] = (idx[v], tgt); bal += tgt; continue
            keep.append(p)
        open_ = keep
        if pct and each and open_:
            fls = [((c[v] - p[2]) * p[1] - (sp[v] if p[1] == -1 else 0)) for p in open_]
            eqv = bal + sum(fls); keep = []
            for p, f in zip(open_, fls):
                if v > p[6] and f >= pct / 100 * eqv: res[p[0]] = (idx[v], f); bal += f; hits += 1
                else: keep.append(p)
            open_ = keep
        if pct and not each and open_:
            fl = sum(((c[v] - p[2]) * p[1] - (sp[v] if p[1] == -1 else 0)) for p in open_)
            if fl >= pct / 100 * bal:
                for p in open_: res[p[0]] = (idx[v], (c[v] - p[2]) * p[1] - (sp[v] if p[1] == -1 else 0))
                bal += fl; open_ = []; hits += 1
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
    d = s.groupby(s.index.normalize()).sum().reindex(T.DAYS, fill_value=0)
    eq = s.cumsum().to_numpy(); mb = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
    return {'Profit': round(s.sum()), 'Win %': round(100 * (s > 0).mean()), 'Worst d': round(d.min()), 'Min bal': round(mb),
            'Closes': hits}

RULES = {'normal': None, '3%': 3, '5%': 5, '10%': 10, '15%': 15, '20%': 20, '30%': 30, '50%': 50}
EACH = {'normal': None, '1%': 1, '2%': 2, '3%': 3, '5%': 5, '10%': 10}
if __name__ == '__main__':
    for v in ('Chosen', '+Both', 'Robust'):
        print(T.Y, v); print(pd.DataFrame({k: portfolio(T.V[v], p) for k, p in RULES.items()}).T.to_string(), flush=True)
        print(T.Y, v, 'EACH TRADE'); print(pd.DataFrame({k: portfolio(T.V[v], p, True) for k, p in EACH.items()}).T.to_string(), flush=True)
