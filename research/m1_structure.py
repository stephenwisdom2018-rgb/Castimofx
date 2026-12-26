"""Owner 26 Dec: the M5 STRUCTURE plan on the 1-minute chart (owner_af_buyE.entries_piv tf=1): pivot high with RSI >= 68
that is a higher high, pull back, buy back at that high; stop $1 under the pull back (cap), trail. One trade at a time.
2026 at 0.01, alone; versus the M5 version."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.owner_af_buyE as B, research.owner_af_run as OR, research.owner_af_ideas as I
m = I.load('data/XAUUSDb_M1_2025-12_2026-12.csv'); S, E = '2026-01-01', '2026-12-24'
def rep(r):
    if not len(r): return 'no trades'
    eq = r.pnl.cumsum().to_numpy(); dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()
    mo = r.groupby(r.out.dt.to_period('M')).pnl.sum(); gp, gl = r.pnl[r.pnl > 0].sum(), -r.pnl[r.pnl < 0].sum()
    return f"net {r.pnl.sum():+.0f} | trades {len(r)} ({len(r)/253:.1f}/day) | win {100*(r.pnl>0).mean():.0f}% | PF {gp/gl:.2f} | drop {dd:.0f} | green {(mo>0).sum()}/12 | months {[round(v) for v in mo]}"
OUT = []
for tf, piv, cap, trail in ((5, 3, 20, 40), (1, 3, 20, 40), (1, 3, 10, 20), (1, 3, 10, 10), (1, 5, 20, 40), (1, 5, 10, 20)):
    st = B.entries_piv(m, S, E, tf=tf, piv=piv, cap=cap, max_h=8 if tf == 5 else 2)
    r = OR.sim(m, st, sl=30, tp=999, trail=trail, arm=trail)
    print(f"M{tf} piv{piv} cap{cap} trail{trail}:", rep(r), flush=True)
    if tf == 1: r.assign(tag=f'piv{piv}_cap{cap}_tr{trail}').to_csv(f'research/m1_structure_piv{piv}_cap{cap}_tr{trail}.csv', index=False)
# RESULTS 26 Dec (2026, 0.01): M5 +2,239 PF 1.39 drop 304 11/12 green. M1 best +1,015 (piv5 cap20 trail40) PF 1.10 drop 903
#   7/12 green; other M1 settings +669 to -76, drops 715-1,016. M1 = more trades, more noise -> rejected; keep M5.
