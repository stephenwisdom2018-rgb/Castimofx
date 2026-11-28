"""Owner (28 Nov): winning trades often keep running after our target. Search take-profit / stop-loss combinations.
Same Robust entries (main, E-A zone, zone micro, double bottom, 3-micro re-entries), exits re-simulated on M1 with
spread: fixed target k x risk, stop x m, break-even after 1R, trailing stop, bigger target only with the daily trend
(daily close vs SMA 20, last closed day). Day rule (+$20 / break-even after a red start) and quality hours on. 0.01.
Note: re-entry and zone re-arm timing is kept from the base run (approximation; winners are re-checked in full).
Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.micro3_reentry as MR, research.micro3_zone as Z, research.reentry_v2 as R, research.more_trades as M

Y = sys.argv[1]
S, E = ('2026-01-01', '2026-11-26') if Y == '2026' else ('2025-02-01', '2025-08-01')
MZd = Z.micro_zone(per=3, g_rsi=32, detail=True)

# entries: (time, fi, d, entry, risk, base target distance, kind)
ENT = []
for kind, L in (('zone', MR.EAZ), ('db', MR.DB), ('mz', MZd)):
    for x in L: ENT.append((x[0], x[2], x[3], x[4], abs(x[5] - x[4]) / 2, abs(x[5] - x[4]), kind))
for x in MR.MAIN: ENT.append((x[0], x[2], x[3], x[4], 30.0, abs(x[5] - x[4]), 'main'))
# 3-micro re-entries after a losing zone-micro / double-bottom trade (same rule as micro3_reentry.reentries, max 1)
for t, p, fi, d, e, T, ex in list(MZd) + list(MR.DB):
    if p >= 0: continue
    o, h, l, c, sp, idx, up, dn = MR.ARR[fi]; n = len(c); j = idx.get_loc(ex); sig = up if d == 1 else dn
    u = next((v for v in range(j + 1, min(n, j + 1440)) if sig[v]), None)
    if u is None or not M.keep(fi, idx[u], d): continue
    ent = c[u] + (sp[u] if d == 1 else 0)
    ext = l[j:u + 1].min() if d == 1 else h[j:u + 1].max()
    risk = max(abs(ent - ext) + 1, 5)
    ENT.append((idx[u], fi, d, ent, risk, 2 * risk, '3m'))
ENT = sorted(x for x in ENT if S <= str(x[0]) < E)

# daily trend per file: +1 above SMA20, -1 below (last closed day)
TREND = []
for df, *_ in R.prep:
    dc = df.close.resample('1D').last().dropna(); s = dc.rolling(20).mean()
    TREND.append(np.sign(dc - s).shift(1))
for x in ENT:
    pass
WIN = 14400   # max 10 days in a trade

def exit_of(x, tk, sm, be, act, trail, cond):
    t, fi, d, e, risk, tdist, kind = x
    o, h, l, c, sp, idx, *_ = MR.ARR[fi]
    i0 = idx.get_loc(t); i1 = min(len(c), i0 + 1 + WIN)
    with_trend = TREND[fi].asof(t) == d
    use = (cond == 'all') or (cond == 'trend' and with_trend)
    base_t = tdist if kind == 'main' else 2 * risk
    rk = risk * sm if use else risk
    tgt_d = (tdist * tk / 2 if kind == 'main' else tk * risk) if use else base_t
    hh = h[i0 + 1:i1]; ll = l[i0 + 1:i1]; ss = sp[i0 + 1:i1]
    fav = (hh - e) if d == 1 else (e - (ll + ss))          # best excursion each bar
    adv = (e - ll) if d == 1 else ((hh + ss) - e)          # worst excursion each bar
    stop = np.full(len(hh), -rk)                           # stop as P&L level
    if use and (be or trail):
        pk = np.maximum.accumulate(np.r_[0, fav[:-1]])     # best excursion before this bar
        if be: stop = np.where(pk >= risk, np.maximum(stop, 0.0), stop)
        if trail: stop = np.where(pk >= act * risk, np.maximum(stop, pk - trail * risk), stop)
    hit_s = np.nonzero(-adv <= stop)[0]; hit_t = np.nonzero(fav >= tgt_d)[0] if tgt_d else np.array([], int)
    js = hit_s[0] if len(hit_s) else 10**9; jt = hit_t[0] if len(hit_t) else 10**9
    if js == 10**9 and jt == 10**9:
        k = len(hh) - 1; px = c[i0 + 1 + k]; pnl = (px - e) if d == 1 else (e - px - ss[k])
    elif js <= jt: k = js; pnl = stop[k]
    else: k = jt; pnl = tgt_d
    return idx[i0 + 1 + k], pnl

DAYS = pd.bdate_range(S, pd.Timestamp(E) - pd.Timedelta(days=1))
def day_rule(T):
    out = []; day = None
    for e, ex, p, d0 in T:
        if day != e.date(): day, taken, neg = e.date(), [], False
        closed = sum(q[2] for q in taken if q[1] <= e)
        if closed < 0: neg = True
        if closed >= 20 or (neg and closed >= 0): continue
        taken.append((e, ex, p, d0)); out.append((e, ex, p, d0))
    return out

def report(K):
    s = pd.Series([q[2] for q in K], index=[q[1] for q in K]).sort_index()
    d = s.groupby(s.index.normalize()).sum().reindex(DAYS, fill_value=0)
    w = d.resample('W').sum(); m = d.resample('ME').sum()
    eq = s.cumsum().to_numpy(); mb = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
    pf = s[s > 0].sum() / -s[s < 0].sum()
    return dict(Profit=round(s.sum()), Trades=len(s), Win=round(100 * (s > 0).mean()), PF=round(pf, 2),
                AvgWin=round(s[s > 0].mean(), 1), AvgLoss=round(s[s < 0].mean(), 1), MinBal=round(mb),
                BestDay=round(d.max()), WorstDay=round(d.min()), GreenD=round(100 * (d > 0).mean()), RedD=round(100 * (d < 0).mean()),
                BestWk=round(w.max()), WorstWk=round(w.min()), BestMo=round(m.max()), WorstMo=round(m.min()),
                months=m.round(0).astype(int).tolist(), weeks=w)

def run(tk=2, sm=1.0, be=False, act=0, trail=0, cond='all'):
    T = []
    for x in ENT:
        ex, p = exit_of(x, tk, sm, be, act, trail, cond)
        T.append((pd.Timestamp(x[0]), pd.Timestamp(ex), float(p), x))
    return report(day_rule(T))

GRID = {'base 2R': {}}
for tk in (1.5, 2.5, 3, 4, 5, 6): GRID[f'target {tk}R'] = dict(tk=tk)
for tk in (3, 4, 6): GRID[f'target {tk}R trend only'] = dict(tk=tk, cond='trend')
for sm in (0.75, 1.5): GRID[f'stop x{sm}'] = dict(sm=sm)
GRID['2R + BE at 1R'] = dict(be=True)
for tk in (3, 4): GRID[f'{tk}R + BE at 1R'] = dict(tk=tk, be=True)
for act, tr in ((1, 1), (1.5, 1), (2, 1), (2, 1.5), (3, 1.5), (2, 0.5)):
    GRID[f'trail from {act}R by {tr}R'] = dict(tk=0, act=act, trail=tr)
    GRID[f'trail from {act}R by {tr}R trend'] = dict(tk=0, act=act, trail=tr, cond='trend')
for tk in (4, 6): GRID[f'{tk}R + trail 2R/1R'] = dict(tk=tk, act=2, trail=1)

if __name__ == '__main__':
    rows = {}
    for k, kw in GRID.items():
        r = run(**kw); rows[k] = {a: b for a, b in r.items() if a not in ('months', 'weeks')}
        print(Y, k, rows[k], flush=True)
    pd.DataFrame(rows).T.to_csv(f'research/tp_sl_grid_{Y}.csv')
