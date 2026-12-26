"""Owner 26 Dec: gross profit vs gross loss -> try BIGGER take profits on the final version (no legs, max 5, confirm +$1).
Each main/zone/re-entry/3-green/chain winner that closed AT its target is continued on the M1 path with target x F
(same stop: main $30, zones/re-entries/3-green/chain their own risk). M5 structure (trailing) unchanged. 0.01, 2026."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.owner_af_ideas as I, research.late_entry as L
T0 = pd.read_csv('research/mix_mid_2026.csv', parse_dates=['t', 'out']).sort_values('t').reset_index(drop=True)
X = pd.read_csv('research/mix_mid_2026_exc.csv', parse_dates=['t', 'out']).sort_values('t').reset_index(drop=True)
assert len(X) == len(T0) and (X.t.values == T0.t.values).all()
T0['mfe'] = X.mfe
m = I.load('data/XAUUSDb_M1_2025-12_2026-12.csv'); mt = m.index; h, l, sp = m.h.to_numpy(), m.l.to_numpy(), m.sp.to_numpy()
def extend(F):
    T = T0.copy(); n_ext = n_win = 0
    if F == 1: return T, 0, 0
    for i, r in enumerate(T0.itertuples()):
        if r.eng == 'm5' or np.isnan(r.tgt) or r.pnl <= 0: continue
        td = abs(r.tgt - r.e)
        if r.pnl < td - 0.5: continue                     # closed for another reason, not at the target
        d, e = r.d, r.e; nT = e + d * td * F; st = e - d * r.risk; cost = td - r.pnl
        a = mt.searchsorted(r.out) + 1; n_ext += 1
        for k in range(a, len(mt)):
            adv = l[k] if d == 1 else h[k] + sp[k]; fav = h[k] if d == 1 else l[k] + sp[k]
            if (adv <= st) if d == 1 else (adv >= st): T.at[i, 'pnl'] = -r.risk - cost; T.at[i, 'out'] = mt[k]; break
            if (fav >= nT) if d == 1 else (fav <= nT): T.at[i, 'pnl'] = td * F - cost; T.at[i, 'out'] = mt[k]; n_win += 1; break
    return T, n_ext, n_win
if __name__ == '__main__':
    for F in (1, 1.5, 2, 3):
        T, ne, nw = extend(F); L.T = T
        print(f'target x{F}: winners extended {ne}, still won {nw} |', L.score(*L.apply(X=1)), flush=True)
        T.to_csv(f'research/bigger_tp_x{F}.csv', index=False)
# RESULTS 26 Dec (0.01, final version): target x1 +11,993 PF 1.68 drop 389; x1.5 +9,630 drop 736; x2 +8,223 drop 656
#   (3 red months); x3 +9,940 PF 1.67 drop 794. M5 trail 40/60/80/120: +2,239/+1,671/+2,020/+1,979, drops 304-621.
#   Bigger targets: fewer winners reach them, the rest turn into full stops -> rejected; keep current targets.
