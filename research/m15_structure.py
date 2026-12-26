"""Owner 26 Dec: the structure plan on M15 (owner_af_buyE.entries_piv tf=15). 2026 at 0.01 vs M5."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.owner_af_buyE as B, research.owner_af_run as OR, research.owner_af_ideas as I
m = I.load('data/XAUUSDb_M1_2025-12_2026-12.csv'); S, E = '2026-01-01', '2026-12-24'
def rep(r):
    if not len(r): return 'no trades'
    eq = r.pnl.cumsum().to_numpy(); dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()
    mo = r.groupby(r.out.dt.to_period('M')).pnl.sum(); gp, gl = r.pnl[r.pnl > 0].sum(), -r.pnl[r.pnl < 0].sum()
    return f"net {r.pnl.sum():+.0f} | trades {len(r)} ({len(r)/253:.1f}/day) | win {100*(r.pnl>0).mean():.0f}% | PF {gp/gl:.2f} | drop {dd:.0f} | green {(mo>0).sum()}/12 | months {[round(v) for v in mo]}"
for piv, cap, trail, mh in ((3, 20, 40, 8), (3, 30, 40, 24), (3, 30, 60, 24), (2, 20, 40, 12), (3, 40, 80, 24)):
    st = B.entries_piv(m, S, E, tf=15, piv=piv, cap=cap, max_h=mh)
    r = OR.sim(m, st, sl=50, tp=999, trail=trail, arm=trail)
    print(f"M15 piv{piv} cap{cap} trail{trail} wait{mh}h:", rep(r), flush=True)
    r.to_csv(f'research/m15_structure_piv{piv}_cap{cap}_tr{trail}.csv', index=False)
# RESULTS 26 Dec (2026, 0.01): best M15 piv3 cap20 trail40 +1,199 PF 1.48 drop 217 (0.9 trades/day, 9/12 green);
#   biggest net +1,669 (cap40 trail80) but drop 714. M5 +2,239 PF 1.39 drop 304. As an extra engine it is far below the
#   owner's $24,000/yr rule -> not added.
