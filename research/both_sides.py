"""Owner 26 Dec: where a trade appears there are usually TWO trades, opposite ways, in the range. Take BOTH at the same time:
the normal trade (unchanged) + an OPPOSITE trade at the same price; each takes its own profit. Opposite trade: target =
F x the normal target distance (or $X), stop = the normal trade's risk mirrored (or none = closes when the normal trade
closes). Option: only when the entry is in the middle (25-75%) of yesterday's range. Final version list, 0.01.
Usage: python research/both_sides.py 2026-12"""
import sys, os, io, contextlib; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
M = sys.argv[1] if len(sys.argv) > 1 else '2026-12'; sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    import research.range_filter as RF
import research.hedge_ideas as HI
T0, p, take = HI.T0, HI.p, HI.take; mt, h, l, sp, c = HI.mt, HI.h, HI.l, HI.sp, HI.BT.m.c.to_numpy(); n = len(mt)
H, Lw = RF.R['prev day']; Hv, Lv = H.reindex(T0.t).to_numpy(), Lw.reindex(T0.t).to_numpy()
pos = np.where(T0.d == 1, (T0.e - Lv) / (Hv - Lv), (Hv - T0.e) / (Hv - Lv))
M0 = pd.Timestamp(M); M1 = M0 + pd.offsets.MonthBegin(1)
inM = ((T0.t >= M0) & (T0.t < M1)).to_numpy() & take
def opp(i, F, fixed, stop):
    r = T0.iloc[i]; x = -r.d; e = c[mt.searchsorted(r.t)] + (sp[mt.searchsorted(r.t)] if x == 1 else 0)
    td = fixed if fixed else (abs(r.tgt - r.e) if r.tgt == r.tgt else 40.0) * F
    risk = r.risk if r.risk == r.risk and r.risk > 0 else 20.0
    tg = e + x * td; a = mt.searchsorted(r.t) + 1
    b = n if stop else mt.searchsorted(r.out) + 1
    adv = l[a:b] if x == 1 else h[a:b] + sp[a:b]; fav = h[a:b] if x == 1 else l[a:b] + sp[a:b]
    t = np.nonzero((fav >= tg) if x == 1 else (fav <= tg))[0]; ti = t[0] if len(t) else 10**9
    if stop:
        st = e - x * risk; s = np.nonzero((adv <= st) if x == 1 else (adv >= st))[0]; si = s[0] if len(s) else 10**9
        if si < ti: return mt[a + si], -risk - 0.1
        if ti < 10**9: return mt[a + ti], td - 0.1
        return mt[n - 1], (c[n - 1] - e) * x
    if ti < 10**9: return mt[a + ti], td - 0.1
    k = min(b - 1, n - 1); return mt[k], (c[k] - e) * x - 0.1          # closes with the normal trade
def run(F=1.0, fixed=None, stop=True, mid=False):
    base = pd.Series(p[inM], index=T0.out[inM]); add = []
    for i in np.nonzero(inM)[0]:
        if mid and not (0.25 < pos[i] < 0.75): continue
        add.append(opp(i, F, fixed, stop))
    o = pd.Series([a[1] for a in add], index=[a[0] for a in add]); s = pd.concat([base, o]).sort_index(); eq = s.cumsum().to_numpy()
    dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()
    return dict(normal=round(base.sum()), opposite=round(o.sum()) if len(o) else 0, opp_trades=len(o), opp_win=round(100 * (o > 0).mean()) if len(o) else 0,
                total=round(s.sum()), drop=round(dd))
if __name__ == '__main__':
    pass
    for lab, kw in (('same target, same stop', dict(F=1, stop=True)), ('half target, same stop', dict(F=0.5, stop=True)),
                    ('$10 target, same stop', dict(fixed=10, stop=True)), ('same target, closes with normal', dict(F=1, stop=False)),
                    ('$10 target, closes with normal', dict(fixed=10, stop=False))):
        for mid in (False, True):
            print(M, lab, '| only mid-range' if mid else '| every trade', run(mid=mid, **kw), flush=True)
# DEC 2026 (0.01): normal +335 (drop see run). Opposite at same price, same target + same stop, ONLY mid-range (25-75% of yesterday): +125 (77 trades, 27% win), total +460, drop 279; every trade: -156. $10 target closes-with-normal mid-range +43 (71% win).
