"""Owner 26 Dec: tricks to raise the win rate and cut losses (final version, max 5, confirm +$1), 0.01, 2026.
1) TIME STOP: if a trade is not +$X after N minutes, close it at that price (if still open).
2) HALF CLOSE: bank half at +$X, the other half runs to the normal exit (stop moves to entry for the half? no - same stop).
3) EARLY CUT: close when it is -$Y and has never been +$Z (gave nothing)."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.hedge_ideas as HI
T0, p, take = HI.T0, HI.p, HI.take; mt, h, l, sp, c = HI.mt, HI.h, HI.l, HI.sp, HI.BT.m.c.to_numpy()
K = T0[take].reset_index(drop=True); P0 = p[take]
def stats(P, out=None):
    s = pd.Series(P, index=K.out if out is None else out).sort_index(); eq = s.cumsum().to_numpy()
    dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max(); los = s[s < 0]
    return dict(net=round(s.sum()), win=round(100 * (s > 0).mean()), avg_loss=round(los.mean(), 1), losses=len(los), gross_loss=round(-los.sum()), PF=round(s[s > 0].sum() / -los.sum(), 2), drop=round(dd))
def path(r):
    a, b = mt.searchsorted(r.t) + 1, mt.searchsorted(r.out) + 1
    fav = (h[a:b] - r.e) if r.d == 1 else (r.e - (l[a:b] + sp[a:b])); adv = (l[a:b] - r.e) if r.d == 1 else (r.e - (h[a:b] + sp[a:b]))
    cl = (c[a:b] - r.e) * r.d - (sp[a:b] if r.d == -1 else 0)
    return a, fav, adv, cl
PATHS = [path(r) for r in K.itertuples()]
def time_stop(N, X):
    P = P0.copy(); O = K.out.to_numpy().copy()
    for i, (a, fav, adv, cl) in enumerate(PATHS):
        if len(fav) <= N: continue
        if fav[:N].max() < X: P[i] = cl[N - 1] - 0.1; O[i] = mt[a + N - 1]
    return stats(P, O)
def half_close(X):
    P = P0.copy()
    for i, (a, fav, adv, cl) in enumerate(PATHS):
        if len(fav) and fav.max() >= X: P[i] = 0.5 * X + 0.5 * P0[i]
    return stats(P)
def early_cut(Y, Z):
    P = P0.copy(); O = K.out.to_numpy().copy()
    for i, (a, fav, adv, cl) in enumerate(PATHS):
        if not len(fav): continue
        bad = np.nonzero(adv <= -Y)[0]
        if len(bad) and fav[:bad[0] + 1].max() < Z and P0[i] < 0 and -P0[i] > Y: P[i] = -Y - 0.1; O[i] = mt[a + bad[0]]
        elif len(bad) and fav[:bad[0] + 1].max() < Z and P0[i] >= 0: P[i] = -Y - 0.1; O[i] = mt[a + bad[0]]   # winners cut too
    return stats(P, O)
if __name__ == '__main__':
    print('now:', stats(P0))
    for N, X in ((15, 3), (30, 3), (30, 5), (60, 5), (60, 10), (120, 10)): print(f'time stop: not +${X} after {N} min -> close:', time_stop(N, X), flush=True)
    for X in (5, 10, 15, 20): print(f'half close at +${X}:', half_close(X), flush=True)
    for Y, Z in ((10, 2), (15, 3), (20, 5), (10, 5)): print(f'early cut at -${Y} if never +${Z}:', early_cut(Y, Z), flush=True)
# RESULTS 26 Dec (0.01): now +11,993 win 40% avg loss -14.5 drop 389. Time stop (not +$10 after 120 min) +11,034 win 41%
#   avg loss -13.0 drop 326; (not +$10 after 60) +9,224 win 43% drop 326. Half close +$10: +7,913 win 45% avg loss -9.9
#   drop 256; +$5: +7,486 drop 215 (needs >= 0.02 lot: 0.01 cannot be split). Early cut: no gain (+9,597..+11,300).
