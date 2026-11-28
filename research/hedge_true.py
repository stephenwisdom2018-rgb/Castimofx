"""Owner (28 Nov): hedging. Re-test 'hedge at the stop' (research/hedge_at_stop.py) on TRUE data with Robust+,
day rule, quality hours, real fills, 0.01. A losing trade stays open at its stop and an opposite hedge (same lot) opens
there (spread paid on every hedge); hedge target k x risk, hedge closes at -1R if price gets back to the entry,
re-hedge when the stop level is crossed again; original closes at its target or a hard stop m x risk.
Worst-case order inside each bar. Arg: 2026 or 2025."""
import sys, itertools
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.more_opps as O, research.day_stop as DS, research.day_stop_report as R, research.micro3_reentry as MR

def hedge(fi, d, e, t0, T, risk, k, m):
    o, h, l, c, sp, idx, *_ = MR.ARR[fi]; n = len(h); i0 = idx.get_loc(t0)
    S = e - d * risk; HS = e - d * m * risk; HT = S - d * k * risk
    j = next((v for v in range(i0, n) if ((l[v] <= S) if d == 1 else (h[v] + sp[v] >= S))), None)
    if j is None: return None
    pnl = -sp[j]; on = True; armed = False
    for v in range(j, n):
        lo, hi, s = l[v], h[v], sp[v]
        if (lo <= HS) if d == 1 else (hi + s >= HS):
            return pnl - m * risk + ((m - 1) * risk if on else 0), idx[v]
        tgt = v > j and ((hi >= T) if d == 1 else (lo + s <= T))
        if on:
            back = v > j and ((hi >= e) if d == 1 else (lo <= e))
            ht = (lo <= HT) if d == 1 else (hi >= HT)
            if back: pnl -= risk; on = False; armed = True
            elif ht: pnl += k * risk; on = False
        else:
            if (hi > S) if d == 1 else (lo < S): armed = True
            elif armed and ((lo <= S) if d == 1 else (hi >= S)): on = True; armed = False; pnl -= s
        if tgt: return pnl + abs(T - e) - ((abs(T - e) + risk) if on else 0), idx[v]
    return pnl, idx[n - 1]

base = MR.MAIN + MR.EAZ + O.MZd + MR.DB; main_ids = {id(x) for x in MR.MAIN}
re = []
for x in O.Bre + MR.EAZ + MR.MAIN: re += [(pd.Timestamp(t), pd.Timestamp(ex), p) for t, p, ex in MR.reentries([x], 1, '2R', with_exit=True)]
def build(k=None, m=None):
    out = list(re)
    for x in base:
        t, p, fi, d, e, T, ex = x
        if k and p < 0:
            risk = 30.0 if id(x) in main_ids else abs(T - e) / 2
            r = hedge(fi, d, e, t, T, risk, k, m)
            if r: p, ex = r
        out.append((pd.Timestamp(t), pd.Timestamp(ex), float(p)))
    return sorted(q for q in out if DS.S <= str(q[0]) < DS.E)
def rep(X):
    kk = R.kept(X); s = pd.Series([q[2] for q in kk], index=[q[1] for q in kk]).sort_index()
    d = s.groupby(s.index.normalize()).sum().reindex(DS.DAYS, fill_value=0); w = d.resample('W').sum(); mo = d.resample('ME').sum()
    eq = s.cumsum().to_numpy(); mb = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
    return dict(Profit=round(s.sum()), Win=round(100 * (s > 0).mean()), MinBal=round(mb), WorstDay=round(d.min()), WorstWk=round(w.min()),
                WorstMo=round(mo.min()), Red=round(100 * (d < 0).mean()), months=mo.round().astype(int).tolist())
print(DS.Y, 'Robust+', rep(build()), flush=True)
for k, m in itertools.product((0.5, 1.0), (2, 3)):
    print(DS.Y, f'hedge k{k} m{m}', rep(build(k, m)), flush=True)
