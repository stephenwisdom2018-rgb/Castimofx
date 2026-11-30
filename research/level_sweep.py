"""Owner's fresh idea (30 Nov 2026, charts): KEY LEVEL SWEEP + RECLAIM.
Levels = swing lows / highs on TF bars (pivot with `k` bars each side, known k bars later), kept `life` bars.
BUY: a bar's low goes below a live support level by >= `sweep` $ while TF RSI14 <= rlo (at that sweep), then within `win`
bars a bullish bar closes back ABOVE the level and ABOVE the SMA `ma` -> buy at the next bar open. Stop $1 below the
sweep low (min $5, max `cap`). Target rr x risk ('rr') or the nearest resistance level above (min 1R) ('lvl').
Sells mirror at resistance. One trade at a time, each level used once. Stops on M1 (stop first). 0.01, $0.10 commission."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.wonder as W

def run(m1, S, E, tf=5, k=12, life=2000, sweep=0.5, rlo=32, win=12, ma=10, rr=3.0, tgt='rr', cap=20.0, comm=0.10, both=True):
    b = m1.resample(f'{tf}min', label='left', closed='left').agg(dict(o='first', h='max', l='min', c='last', sp='first')).dropna()
    O, H, L, C, SP = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c', 'sp')); tb = b.index; n = len(O)
    R = W.rsi(C); M = pd.Series(C).rolling(ma).mean().to_numpy()
    mh, ml, ms = m1['h'].to_numpy(), m1['l'].to_numpy(), m1['sp'].to_numpy(); mt = m1.index
    st1 = np.searchsorted(mt.values, tb.values)
    sup, res = [], []                 # [price, born, used]
    armed = {1: [], -1: []}           # [level, extreme, start bar]
    out = []; busy = -1
    for i in range(2 * k + 20, n - 1):
        p = i - k                     # pivot confirmed at i
        if L[p] == L[p - k:p + k + 1].min(): sup.append([L[p], i, False])
        if H[p] == H[p - k:p + k + 1].max(): res.append([H[p], i, False])
        sup = [x for x in sup if i - x[1] < life and not x[2]]; res = [x for x in res if i - x[1] < life and not x[2]]
        # new sweeps on bar i
        for x in sup:
            if L[i] < x[0] - sweep and R[i] <= rlo: x[2] = True; armed[1].append([x[0], L[i], i])
        if both:
            for x in res:
                if H[i] > x[0] + sweep and R[i] >= 100 - rlo: x[2] = True; armed[-1].append([x[0], H[i], i])
        for d in (1, -1):
            keep = []
            for lv, ext, s0 in armed[d]:
                if i - s0 > win: continue
                ext = min(ext, L[i]) if d == 1 else max(ext, H[i])
                ok = (C[i] > lv and C[i] > M[i] and C[i] > O[i]) if d == 1 else (C[i] < lv and C[i] < M[i] and C[i] < O[i])
                if ok and i > s0 and st1[i + 1] > busy and S <= str(tb[i + 1]) < E:
                    e = O[i + 1] + (SP[i + 1] if d == 1 else 0)
                    risk = max(abs(e - ext) + 1.0, 5.0)
                    if risk > cap: continue
                    if tgt == 'lvl':
                        cands = [x[0] for x in (res if d == 1 else sup) if (x[0] - e) * d > risk]
                        T = (min(cands) if d == 1 else max(cands)) if cands else e + d * rr * risk
                    else: T = e + d * rr * risk
                    stop = e - d * risk; a0 = st1[i + 1]
                    hs = (ml[a0:] <= stop) if d == 1 else (mh[a0:] + ms[a0:] >= stop)
                    ht = (mh[a0:] >= T) if d == 1 else (ml[a0:] + ms[a0:] <= T)
                    ks = int(np.argmax(hs)) if hs.any() else 10**9; kt = int(np.argmax(ht)) if ht.any() else 10**9
                    if ks == kt == 10**9: continue
                    if ks <= kt: out.append((tb[i + 1], mt[a0 + ks], -risk - comm)); busy = a0 + ks
                    else: out.append((tb[i + 1], mt[a0 + kt], abs(T - e) - comm)); busy = a0 + kt
                    continue
                keep.append([lv, ext, s0])
            armed[d] = keep
    return [(pd.Timestamp(a), pd.Timestamp(c), float(p)) for a, c, p in out]
