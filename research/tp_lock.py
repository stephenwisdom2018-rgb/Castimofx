"""Owner 26 Dec idea: at the take-profit point do NOT close; open the OPPOSITE trade there (profit locked, 2 trades).
The next PLANNED signal decides: its direction runs, the other leg is closed. The runner's stop = the lock price P (it can
only give back what it gained since P), its target = P + the same target distance; at that target the same thing repeats
(lock again). If the runner is already past P against it when the signal comes, both close at once (loss vs P).
Applied to every main/zone/re-entry/3-green/chain winner that closed at its target (final version, max 5, confirm +$1).
Extra P&L is on top of the normal list (the locked TD is already in it). Costs $0.10 per open/close. 0.01, 2026."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.hedge_ideas as HI
T0, p, take = HI.T0, HI.p, HI.take; mt, h, l, sp, c = HI.mt, HI.h, HI.l, HI.sp, HI.BT.m.c.to_numpy(); n = len(mt)
sig_t = T0.t.to_numpy()[HI.L.apply(X=1)[1]]; sig_d = T0.d.to_numpy()[HI.L.apply(X=1)[1]]
SL = 0.5
def runner(P, t0, TD, max_rounds, wait_h):
    """locked at price P from time t0 -> list of (time, extra pnl)."""
    out = []; rounds = 0
    while rounds < max_rounds:
        j = np.searchsorted(sig_t, np.datetime64(t0), 'right')
        lim = np.datetime64(pd.Timestamp(t0) + pd.Timedelta(hours=wait_h))
        if j >= len(sig_t) or sig_t[j] > lim:                 # no signal in time: unlock flat at P (both legs closed)
            out.append((min(lim, np.datetime64(mt[-1])), -0.2)); break
        x = sig_d[j]; k = mt.searchsorted(sig_t[j]); px = c[k] + (sp[k] if x == -1 else 0)
        # the locked pair is worth TD whatever the price: closing the other leg at px costs nothing; the runner starts at px
        st, tg = px - x * SL * TD, px + x * TD; a = k + 1
        adv = l[a:] if x == 1 else h[a:] + sp[a:]; fav = h[a:] if x == 1 else l[a:] + sp[a:]
        s = np.nonzero((adv <= st) if x == 1 else (adv >= st))[0]; t = np.nonzero((fav >= tg) if x == 1 else (fav <= tg))[0]
        si = s[0] if len(s) else 10**9; ti = t[0] if len(t) else 10**9
        if si == ti == 10**9: out.append((mt[-1], (c[-1] - px) * x - 0.2)); break
        if si <= ti: out.append((mt[a + si], -SL * TD - 0.2)); break
        out.append((mt[a + ti], TD - 0.2)); P, t0 = tg, mt[a + ti]; rounds += 1   # target: lock again there
    return out
def run(max_rounds=10, wait_h=24):
    add = []
    for i, r in enumerate(T0.itertuples()):
        if not take[i] or r.eng == 'm5' or r.tgt != r.tgt or p[i] <= 0: continue
        TD = abs(r.tgt - r.e)
        if p[i] < TD - 1.5: continue                         # not closed at the target
        add += runner(r.tgt, r.out, TD, max_rounds, wait_h)
    return HI.score(p, add) | dict(locks=sum(1 for _ in add))
if __name__ == '__main__':
    print('now:', HI.score(p, []))
    for sl in (0.0, 0.25, 0.5, 1.0):
        SL = sl
        for mr, w in ((1, 4), (10, 4), (10, 24)):
            print(f'runner stop {sl} x target, max {mr} rounds, unlock {w}h:', run(mr, w), flush=True)
# RESULTS 26 Dec (0.01; locked pair = worth TD at any price, runner starts at the signal price px):
#   now +11,993 drop 389. Runner stop 0: -84. Stop 0.25 x target: 1 round/4h +12,894 drop 412; 10 rounds/4h +12,953 drop 412;
#   10/24h +13,311 drop 438. Stop 0.5: +12,965..+16,393, drops 583-954. Stop 1.0: drops 638-1,772.
#   Best with ~no drop rise: stop 0.25 x target, unlock after 4h with no signal: +~\$900-960/yr, drop +\$23.
