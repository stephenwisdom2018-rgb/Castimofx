"""Owner 26 Dec: SMALLER take profits on the final version (no legs, max 5, confirm +$1). Each main/zone/re-entry/
3-green/chain trade: new target = target x F (or a fixed $X); it wins if the M1 path reaches it before the trade's exit.
M5 structure: smaller trail / fixed TP via owner_af_run.sim. 0.01, 2026."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.owner_af_ideas as I, research.late_entry as L
import research.bigger_tp as BT
T0 = BT.T0; m = BT.m; mt, h, l, sp = BT.mt, BT.h, BT.l, BT.sp
def shrink(F=None, fixed=None):
    T = T0.copy(); n = 0
    for i, r in enumerate(T0.itertuples()):
        if r.eng == 'm5' or np.isnan(r.tgt): continue
        td = abs(r.tgt - r.e); nd = td * F if F else min(fixed, td)
        if nd >= td - 1e-9: continue
        cost = 0.0 if r.eng == 'main' else 0.1
        a, b = mt.searchsorted(r.t) + 1, mt.searchsorted(r.out) + 1
        fav = (h[a:b] - r.e) if r.d == 1 else (r.e - (l[a:b] + sp[a:b]))
        hit = np.nonzero(fav >= nd)[0]
        if len(hit): T.at[i, 'pnl'] = nd - cost; T.at[i, 'out'] = mt[a + hit[0]]; n += 1
    return T, n
if __name__ == '__main__':
    for lab, kw in (('x0.75', dict(F=0.75)), ('x0.5', dict(F=0.5)), ('x0.33', dict(F=0.33)), ('max $20', dict(fixed=20)), ('max $10', dict(fixed=10)), ('max $5', dict(fixed=5))):
        T, n = shrink(**kw); L.T = T
        print(f'target {lab}: trades now winning earlier {n} |', L.score(*L.apply(X=1)), flush=True)
    import research.owner_af_buyE as B, research.owner_af_run as OR
    st = B.entries_piv(m, '2026-01-01', '2026-12-24', tf=5, piv=3)
    for lab, kw in (('trail 40', dict(tp=999, trail=40, arm=40)), ('trail 30', dict(tp=999, trail=30, arm=30)), ('trail 20', dict(tp=999, trail=20, arm=20)),
                    ('TP 20', dict(tp=20, trail=None)), ('TP 10', dict(tp=10, trail=None))):
        r = OR.sim(m, st, sl=30, **kw); gp, gl = r.pnl[r.pnl > 0].sum(), -r.pnl[r.pnl < 0].sum(); eq = r.pnl.cumsum().to_numpy()
        print('M5', lab, 'net', round(r.pnl.sum()), 'PF', round(gp / gl, 2), 'drop', round((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()), flush=True)
# RESULTS 26 Dec (0.01): now +11,993 PF 1.68; x0.75 +9,880; x0.5 +7,629; x0.33 +6,152; max $20 +6,097; max $10 +4,103;
#   max $5 +3,464 (drops 374-422 = no gain). M5 trail 30/20 +1,680/+1,298, TP 20/10 +909/+576 (trail 40 +2,239). Rejected.
