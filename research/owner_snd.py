"""Owner 5 Dec 2026: supply & demand (book pages, labelled picture confirmed).
BUY zone: base E = pivot low whose rally F breaks the previous pivot high B (BOS). Zone = E low .. high of the E candle.
'full' = zone sits on the old high B (B inside the zone, +- one zone height). BUY on the FIRST return to the zone top
(limit), stop $0.5 under E, target = rr x risk (book 1:3). Sell = mirror (Drop-Base-Drop). Any timeframe (tf minutes).
Zone dies when price trades through E or after `life` bars of tf. One trade at a time over all zones (mix)."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_levels as O, research.owner_af_ideas as I
from research.owner_box import zigzag

def zones(m1, S, E, tf=15, piv=3, full=False, life=100, body=False, at='top'):
    S, E = pd.Timestamp(S), pd.Timestamp(E)
    b = O.bars(m1, tf); t = b.index; H, L = b.h.to_numpy(), b.l.to_numpy(); z = zigzag(b, piv); out = []
    Bo, Bc = b.o.to_numpy(), b.c.to_numpy()
    for k in range(2, len(z)):
        p0, e, f = z[k - 2], z[k - 1], z[k]                    # p0 = B (prior pivot), e = base, f = BOS swing
        d = 1 if e[1] == 'L' else -1
        if d * (f[2] - p0[2]) <= 0: continue                    # F must break B
        lo = e[2]; top = (H[e[0]] if d == 1 else L[e[0]]) if not body else (max(Bo[e[0]], Bc[e[0]]) if d == 1 else min(Bo[e[0]], Bc[e[0]]))
        if abs(top - lo) < 0.3: top = lo + d * 0.3
        if full:
            h = abs(top - lo)
            if not (min(lo, top) - h <= p0[2] <= max(lo, top) + h): continue
        t0 = t[min(f[0] + piv + 1, len(t) - 1)]
        if at == 'mid': top = (top + lo) / 2
        if S <= t0 < E: out.append(dict(t0=t0, d=d, top=top, lo=lo, tend=t0 + pd.Timedelta(minutes=tf * life), tf=tf))
    return pd.DataFrame(out)

def trades(m1, zs, rr=3.0, buf=0.5, min_risk=1.0, max_risk=30.0, sl_fix=None, tp_fix=None, be=None):  # be=x: stop to entry once +x R
    mt = m1.index; mh, ml, ms, mo = m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.o.to_numpy()
    cand = []
    for z in zs.itertuples():                                   # first touch of each zone
        j, j1 = mt.searchsorted(z.t0), mt.searchsorted(z.tend); d = z.d
        while j < min(j1, len(mt) - 1):
            if (ml[j] + ms[j] <= z.top) if d == 1 else (mh[j] >= z.top):
                e = min(z.top, mo[j] + ms[j]) if d == 1 else max(z.top, mo[j]); stp = z.lo - d * buf
                if sl_fix: stp = e - d * sl_fix
                risk = d * (e - stp); tgt = e + d * (tp_fix if tp_fix else rr * risk)
                if min_risk <= risk <= max_risk: cand.append((mt[j], j, d, e, stp, tgt, z.tf))
                break
            j += 1
    cand.sort(); busy = pd.Timestamp(0); rows = []
    for t, j, d, e, stp, tp, tf in cand:
        if t <= busy: continue
        k = j; worst = 0.0; px = None; stp0 = stp
        if (d == 1 and ml[j] <= stp) or (d == -1 and mh[j] + ms[j] >= stp): px = stp     # same bar: stop first
        while px is None and k + 1 < len(mt):
            k += 1; lo = ml[k] if d == 1 else mh[k] + ms[k]; hi = mh[k] if d == 1 else ml[k] + ms[k]
            if d * (lo - stp) <= 0: px = stp; break
            worst = min(worst, d * (lo - e))
            if d * (hi - tp) >= 0: px = tp; break
            if be and d * (hi - e) >= be * abs(e - stp0): stp = e if d == 1 else e   # break-even
        if px is None: break
        rows.append(dict(t=t, out=mt[k], d=d, tf=tf, pnl=d * (px - e) - 0.10, worst=worst)); busy = mt[k]
    return pd.DataFrame(rows)

def stats(r):
    if not len(r): return dict(trades=0, win=0, net=0, min_bal=0)
    eq = r.pnl.cumsum().to_numpy(); base = np.r_[0, eq][:-1]; pk = np.maximum.accumulate(np.r_[0, eq])[:-1]
    return dict(trades=len(r), win=round(100 * (r.pnl > 0).mean()), net=round(r.pnl.sum()), min_bal=round((pk - (base + r.worst)).max()))

if __name__ == '__main__':
    m = I.load('data/XAUUSDb_M1_2025-12_2026-11.csv')
    S, E = os.environ.get('S', '2026-03-01'), os.environ.get('E', '2026-04-01')
    for full in (False, True):
        allz = []
        for tf in (5, 15, 30, 60, 240):
            zs = zones(m, S, E, tf=tf, full=full); allz.append(zs)
            r = trades(m, zs); print('full' if full else 'all ', f"M{tf:<3d}", 'zones', len(zs), stats(r), flush=True)
        r = trades(m, pd.concat(allz)); print('full' if full else 'all ', 'MIX ', stats(r), flush=True)
