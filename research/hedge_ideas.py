"""Owner 26 Dec: hedging ideas on the final version (no legs, max 5, confirm +$1), 0.01, 2026.
A) STOP -> HEDGE: when a trade reaches its stop, instead of closing it, open the SAME size opposite (net flat = loss locked).
   Release: if price goes further our hedge's way by k x risk, close both with the hedge's gain; if price comes back to the
   original entry, close both (hedge loses, original back to 0). Equivalent to close + reverse trade with stop at the entry.
B) HALF HEDGE: at -50% of the stop, open half size opposite with target = the stop distance; original keeps its stop.
Each counts as extra P&L on top of the normal trade list."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.bigger_tp as BT, research.late_entry as L
T0 = BT.T0.copy(); mt, h, l, sp = BT.mt, BT.h, BT.l, BT.sp; n = len(mt)
p, take = L.apply(X=1)
_tt, _oo = T0.t.to_numpy(), T0.out.to_numpy(); _pend = []; kept = np.zeros(len(T0), bool)
for _j in range(len(T0)):                      # the max-5 filter, as late_entry.score
    if not take[_j]: continue
    _pend = [o for o in _pend if o > _tt[_j]]
    if len(_pend) < 5: _pend.append(_oo[_j]); kept[_j] = True
take = kept
def path(d, e, a, tgt, stop):
    """from bar a: first of target / stop for direction d -> (pnl, exit bar)."""
    adv = l[a:] if d == 1 else h[a:] + sp[a:]; fav = h[a:] if d == 1 else l[a:] + sp[a:]
    s = np.nonzero((adv <= stop) if d == 1 else (adv >= stop))[0]; t = np.nonzero((fav >= tgt) if d == 1 else (fav <= tgt))[0]
    si = s[0] if len(s) else 10**9; ti = t[0] if len(t) else 10**9
    if si == ti == 10**9: return 0.0, n - 1
    if si <= ti: return (stop - e) * d - 0.1, a + si
    return (tgt - e) * d - 0.1, a + ti
def ideaA(k):
    P = p.copy(); out = T0.out.to_numpy().copy(); add = []
    for i, r in enumerate(T0.itertuples()):
        if not take[i] or P[i] >= 0: continue
        risk = r.risk if r.risk == r.risk and r.risk > 0 else -r.pnl
        st = r.e - r.d * risk; a = mt.searchsorted(r.out) + 1; hd = -r.d
        pl, kx = path(hd, st, a, st + hd * k * risk, r.e)        # hedge from the stop, back at entry = hedge stop
        add.append((mt[min(kx, n - 1)], pl))
    return P, add
def ideaB():
    P = p.copy(); add = []
    for i, r in enumerate(T0.itertuples()):
        if not take[i]: continue
        risk = r.risk if r.risk == r.risk and r.risk > 0 else max(-r.pnl, 5)
        lvl = r.e - r.d * risk * 0.5; a0, b0 = mt.searchsorted(r.t) + 1, mt.searchsorted(r.out) + 1
        adv = l[a0:b0] if r.d == 1 else h[a0:b0] + sp[a0:b0]
        hit = np.nonzero((adv <= lvl) if r.d == 1 else (adv >= lvl))[0]
        if not len(hit): continue
        a = a0 + hit[0] + 1; hd = -r.d
        pl, kx = path(hd, lvl, a, lvl + hd * risk, r.e)          # half size, target = stop distance, stop = back at entry
        add.append((mt[min(kx, n - 1)], 0.5 * pl))
    return P, add
def score(P, add):
    T = T0.copy(); T['pnl'] = P; L.T = T; base = L.score(P, take)
    tot = base['net'] + sum(a[1] for a in add)
    s = pd.concat([pd.Series(P[take], index=T.out[take]), pd.Series([a[1] for a in add], index=[a[0] for a in add])]).sort_index()
    eq = s.cumsum().to_numpy(); dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max(); gp, gl = s[s > 0].sum(), -s[s < 0].sum()
    return dict(net=round(s.sum()), hedges=len(add), hedge_pnl=round(sum(a[1] for a in add)), PF=round(gp / gl, 2), drop=round(dd))
if __name__ == '__main__':
    print('now (no hedge):', score(p, []))
    for k in (1, 2, 3): print(f'A stop -> hedge, release at {k}R:', score(*ideaA(k)), flush=True)
    print('B half hedge at -50%:', score(*ideaB()), flush=True)
# RESULTS 26 Dec (0.01, max 5 kept trades): now +11,993 drop 389; A stop->hedge release 1R +12,904 drop 493, 2R +12,985 drop 570, 3R +13,448 drop 631 (1,221 hedges); B half hedge -758 -> +11,235. Hedge = close + reverse; adds ~$900-$1,450/yr (far below the $24k rule) and raises the drop.
