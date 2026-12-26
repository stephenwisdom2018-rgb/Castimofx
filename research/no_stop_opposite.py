"""Owner 26 Dec: NO stop loss; a trade is held until its target, or until an OPPOSITE trade enters (any engine) -> then the
open trades are closed at that price and the new side is taken. Final version (no legs, max 5, confirm +$1). Winners keep
their own exit if it comes before the opposite entry. M5 losers: target = +$40 (then counted break-even). Equity with
floating (hourly). 0.01, 2026."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.bigger_tp as BT, research.late_entry as L
T0 = BT.T0.copy(); mt, h, l, sp, c = BT.mt, BT.h, BT.l, BT.sp, BT.m.c.to_numpy()
p, take = L.apply(X=1); T = T0[take].reset_index(drop=True); T['pnl'] = p[take]
tt, dd = T.t.to_numpy(), T.d.to_numpy()
def px(k, d): return c[k] if d == 1 else c[k] + sp[k]
def build(cap=5, only_taken_flip=False):
    rows = []; pend = []          # dicts: i, out, pnl
    for j in range(len(T)):
        r = T.iloc[j]
        # close / settle open trades
        still = []
        for q in pend:
            if q['out'] <= r.t: rows.append(q); continue
            if dd[q['i']] != r.d:                                  # opposite trade enters -> close at this minute
                k = mt.searchsorted(r.t); e = T.e[q['i']]; q = dict(q, out=r.t, pnl=(px(k, dd[q['i']]) - e) * dd[q['i']] - 0.1, why='opp'); rows.append(q); continue
            still.append(q)
        pend = still
        if len(pend) >= cap: continue
        # this trade's own no-stop exit (target / original winner exit), opposite handled above as later trades come
        if r.pnl > 0: q = dict(i=j, t=r.t, out=r.out, pnl=r.pnl, why='own')
        else:
            td = 40.0 if r.eng == 'm5' else abs(r.tgt - r.e); a = mt.searchsorted(r.t) + 1
            fav = (h[a:] - r.e) if r.d == 1 else (r.e - (l[a:] + sp[a:])); hit = np.nonzero(fav >= td)[0]
            if len(hit): q = dict(i=j, t=r.t, out=mt[a + hit[0]], pnl=0.0 if r.eng == 'm5' else td - 0.1, why='tgt')
            else: k = len(mt) - 1; q = dict(i=j, t=r.t, out=mt[k], pnl=(px(k, r.d) - r.e) * r.d, why='end')
        pend.append(q)
    rows += pend
    K = pd.DataFrame(rows); K['e'] = T.e.to_numpy()[K.i]; K['d'] = dd[K.i]
    hours = pd.date_range('2026-01-02', mt[-1], freq='1h'); hi = mt.searchsorted(hours).clip(max=len(mt) - 1); eq = np.zeros(len(hours))
    for r in K.itertuples():
        a, b = np.searchsorted(hours, r.t), np.searchsorted(hours, r.out)
        if b > a: eq[a:b] += (c[hi[a:b]] - r.e) * r.d
        eq[b:] += r.pnl
    dd_ = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max(); mo = K.groupby(pd.to_datetime(K.out).dt.to_period('M')).pnl.sum()
    gp, gl = K.pnl[K.pnl > 0].sum(), -K.pnl[K.pnl < 0].sum()
    return K, dict(net=round(K.pnl.sum()), trades=len(K), win=round(100 * (K.pnl > 0).mean()), PF=round(gp / gl, 2), drop_with_floating=round(dd_),
                   closed_by_opposite=int((K.why == 'opp').sum()), worst_trade=round(K.pnl.min()), months=[round(v) for v in mo])
if __name__ == '__main__':
    for cap in (5,):
        K, s = build(cap); print('NO STOP, close on opposite:', s, flush=True)
        K.to_csv('research/no_stop_opposite_2026.csv', index=False)
# RESULT 26 Dec (0.01): +5,964 (stops: +11,993), 2,275 trades, 56% win, PF 1.30, 1,531 closed by an opposite entry, worst trade -$183, drop WITH floating $1,239, Jun -31. Rejected.
