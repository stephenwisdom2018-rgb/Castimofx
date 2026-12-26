"""Owner 26 Dec: stop loss, drop, daily drop, losses in a row, daily profit for the best versions (0.01, 2026):
final (no legs, max 5, confirm +$1) and + skip the middle of yesterday's range (25-50% / 25-75%)."""
import sys, os, io, contextlib; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    import research.range_filter as RF
import research.late_entry as L
T0 = RF.T0; H, Lw = RF.R['prev day']; Hv, Lv = H.reindex(T0.t).to_numpy(), Lw.reindex(T0.t).to_numpy()
pos = np.where(T0.d == 1, (T0.e - Lv) / (Hv - Lv), (Hv - T0.e) / (Hv - Lv))
def kept(lo, hi):
    P, tk = L.apply(X=1); tk = tk & ~((pos > lo) & (pos < hi)); tt, oo = T0.t.to_numpy(), T0.out.to_numpy(); pend = []; k = []
    for j in range(len(T0)):
        if not tk[j]: continue
        pend = [o for o in pend if o > tt[j]]
        if len(pend) < 5: pend.append(oo[j]); k.append(j)
    K = T0.iloc[k].copy(); K['pnl'] = P[k]; return K.sort_values('out')
def streak(x):
    best = cur = 0
    for v in x: cur = cur + 1 if v else 0; best = max(best, cur)
    return best
for lab, (lo, hi) in (('Now', (9, 9)), ('Skip 25-50%', (0.25, 0.5)), ('Skip 25-75%', (0.25, 0.75))):
    K = kept(lo, hi); s = K.pnl.to_numpy(); eq = np.cumsum(s); dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()
    D = K.groupby(K.out.dt.normalize()).pnl.sum().reindex(pd.bdate_range('2026-01-01', '2026-12-23'), fill_value=0)
    los = s[s < 0]
    print(lab, dict(year=round(s.sum()), avg_stop=round(-los.mean(), 1), median_stop=round(-np.median(los), 1), biggest_loss=round(-los.min()),
          drop=round(dd), safe=round(1.5 * dd), worst_day=round(D.min()), red_days=int((D < 0).sum()), days=len(D),
          losses_in_row=streak(s < 0), red_days_in_row=streak(D.to_numpy() < 0), avg_day=round(D.mean()), median_day=round(D.median()), best_day=round(D.max()),
          worst_week=round(D.resample('W-FRI').sum().min())))
