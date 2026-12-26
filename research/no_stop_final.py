"""Owner 26 Dec: final version with NO stop loss. Losers are held until price reaches their target (main/zones/re-entries/
3-green/chain) or, for M5 structure, until +$40 (then trailed: counted as break-even); never reached = still open on 23 Dec,
closed at the last price. Max 5 open (stuck trades block new ones), confirm +$1. Equity with FLOATING, hourly. 0.01, 2026."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.bigger_tp as BT
T0 = BT.T0.copy(); mt, h, l, sp, c = BT.mt, BT.h, BT.l, BT.sp, BT.m.c.to_numpy()
p, take = __import__('research.late_entry', fromlist=['x']).apply(X=1)
T = T0[take].reset_index(drop=True); T['pnl'] = p[take]
for i, r in enumerate(T.itertuples()):
    if r.pnl >= 0: continue
    td = 40.0 if r.eng == 'm5' else abs(r.tgt - r.e); a = mt.searchsorted(r.t) + 1
    fav = (h[a:] - r.e) if r.d == 1 else (r.e - (l[a:] + sp[a:]))
    hit = np.nonzero(fav >= td)[0]
    if len(hit): T.at[i, 'pnl'] = (0.0 if r.eng == 'm5' else td - 0.1); T.at[i, 'out'] = mt[a + hit[0]]
    else:
        k = len(mt) - 1; T.at[i, 'pnl'] = (c[k] - r.e) * r.d - (sp[k] if r.d == -1 else 0); T.at[i, 'out'] = mt[k]
pend = []; keep = []
for j, r in enumerate(T.itertuples()):
    pend = [o for o in pend if o > r.t]
    if len(pend) < 5: pend.append(r.out); keep.append(j)
K = T.loc[keep].reset_index(drop=True)
hours = pd.date_range('2026-01-02', mt[-1], freq='1h'); hi = mt.searchsorted(hours).clip(max=len(mt) - 1)
eq = np.zeros(len(hours))
for r in K.itertuples():
    a, b = np.searchsorted(hours, r.t), np.searchsorted(hours, r.out)
    if b > a: eq[a:b] += (c[hi[a:b]] - r.e) * r.d
    eq[b:] += r.pnl
dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()
mo = K.groupby(K.out.dt.to_period('M')).pnl.sum()
print('NO STOP: net', round(K.pnl.sum()), '| trades', len(K), '| win', round(100 * (K.pnl > 0).mean()), '% | still open at the end', int((K.out == mt[-1]).sum()),
      '| biggest drop WITH floating', round(dd), '| worst equity point', round(eq.min()), '| months', [round(v) for v in mo])
# RESULT 26 Dec: no stop -> only 117 trades all year (5 trades stuck from Sep to 23 Dec block everything), net -1,675 at 0.01 incl. 5 still open, drop WITH floating $5,088 (vs $389 with stops). Rejected (as 23 Dec full MIX: -$62,696).
