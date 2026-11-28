"""Owner (28 Nov): basket AND hedge combined. Per Robust+ entry (main, E-A zone, zone micro, double bottom):
1st order at the entry; N-1 more orders (same direction) evenly spaced down to the entry's stop (basket).
At the stop the basket is NOT closed: one opposite hedge order per open basket order opens there.
Hedges: take profit k x risk away; close at -1R if price gets back to the entry; re-hedge when the stop is crossed again.
The whole group closes when the basket (orders + money already taken) is up by the entry's own $ target (only while no
hedge is open), or at a hard stop m x risk (hedges, if open, win down to it). 0.01 per order, $0.10 commission per order,
spread paid on sells/hedges. Worst case inside a candle (hard stop, hedge back-to-entry first; fills before targets).
3-micro re-entries unchanged. Day rule + quality hours. Arg: 2026 or 2025."""
import sys, itertools
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.more_opps as O, research.day_stop as DS, research.day_stop_report as R, research.micro3_reentry as MR

COMM = 0.10

def group(fi, d, e, t0, tdist, risk, N, k, m, hedge=True):
    o, h, l, c, sp, idx, *_ = MR.ARR[fi]; n = len(h); i0 = idx.get_loc(t0)
    lv = [e - d * i * risk / N for i in range(N)]
    filled = [lv[0]]; pend = lv[1:]
    S = e - d * risk; HS = e - d * m * risk; HT = S - d * k * risk
    got = -COMM; H = 0; hedged_once = False; armed = False
    for v in range(i0 + 1, n):
        lo, hi, s = l[v], h[v], sp[v]
        adv = lo if d == 1 else hi + s            # worst price for the basket this bar
        fav = hi if d == 1 else lo + s            # best price for the basket this bar (exit side)
        # hard stop
        if (adv <= HS) if d == 1 else (adv >= HS):
            pnl = got + sum(d * (HS - x) for x in filled) + H * (m - 1) * risk
            return pnl, idx[v]
        # hedges open: back to the entry first (worst case), then their target
        if H:
            if (hi >= e) if d == 1 else (lo <= e): got -= H * risk; H = 0; armed = True
            elif (lo <= HT) if d == 1 else (hi + s >= HT): got += H * k * risk; H = 0; armed = False
        # basket fills on the way to the stop
        for x in list(pend):
            if (adv <= x) if d == 1 else (adv >= x): filled.append(x); pend.remove(x); got -= COMM
        # at the stop
        if (adv <= S) if d == 1 else (adv >= S):
            if not hedge:
                return got + sum(d * (S - x) for x in filled), idx[v]
            if H == 0 and (not hedged_once or armed):
                H = len(filled); hedged_once = True; armed = False; got -= H * (COMM + s)
        elif H == 0 and hedged_once and ((hi > S) if d == 1 else (lo < S)):
            armed = True
        # basket target (no hedge open): whole group up by the entry's own $ target
        if H == 0:
            nf = len(filled); A = sum(filled) / nf
            P = A + d * (tdist - got) / nf
            if (fav >= P) if d == 1 else (fav <= P):
                return tdist, idx[v]
    return got + sum(d * (c[n - 1] - x) for x in filled), idx[n - 1]

base = MR.MAIN + MR.EAZ + O.MZd + MR.DB; main_ids = {id(x) for x in MR.MAIN}
RE = []
for x in O.Bre + MR.EAZ + MR.MAIN: RE += [(pd.Timestamp(t), pd.Timestamp(ex), p) for t, p, ex in MR.reentries([x], 1, '2R', with_exit=True)]

def build(N=None, k=1, m=2, hedge=True):
    out = list(RE)
    for x in base:
        t, p, fi, dd, e, T, ex = x
        if N is not None and DS.S <= str(t) < DS.E:
            risk = 30.0 if id(x) in main_ids else abs(T - e) / 2
            p, ex = group(fi, dd, e, t, abs(T - e), risk, N, k, m, hedge)
        out.append((pd.Timestamp(t), pd.Timestamp(ex), float(p)))
    return sorted(q for q in out if DS.S <= str(q[0]) < DS.E)

def rep(X):
    kk = R.kept(X); s = pd.Series([q[2] for q in kk], index=[q[1] for q in kk]).sort_index()
    d = s.groupby(s.index.normalize()).sum().reindex(DS.DAYS, fill_value=0); w = d.resample('W').sum(); mo = d.resample('ME').sum()
    eq = s.cumsum().to_numpy(); mb = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
    return dict(Profit=round(s.sum()), Win=round(100 * (s > 0).mean()), MinBal=round(mb), BestDay=round(d.max()), WorstDay=round(d.min()),
                BestWk=round(w.max()), WorstWk=round(w.min()), WorstMo=round(mo.min()), Green=round(100 * (d > 0).mean()),
                Red=round(100 * (d < 0).mean()), months=mo.round().astype(int).tolist())

if __name__ == '__main__':
    print(DS.Y, 'Robust+ (normal)', rep(build()), flush=True)
    print(DS.Y, 'basket 2 orders, no hedge', rep(build(2, hedge=False)), flush=True)
    print(DS.Y, 'basket 3 orders, no hedge', rep(build(3, hedge=False)), flush=True)
    for N, k, m in itertools.product((1, 2, 3), (0.5, 1.0), (2, 3)):
        print(DS.Y, f'basket {N} + hedge k{k} m{m}', rep(build(N, k, m)), flush=True)
