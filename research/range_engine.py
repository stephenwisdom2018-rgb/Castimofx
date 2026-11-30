"""Owner (30 Nov): a 'quiet market' engine for the time the bot waits. Only when there is NO trend (M15 ADX14 below
`adx`), mean reversion on M5: close below the lower Bollinger band (20, k) and M5 RSI14 <= rlo -> BUY at the next M5 open
(mirror for sells). Target: the middle band at entry ('mid') or a fixed $; stop fixed $. One trade at a time.
Stops/targets checked on M1 (stop first). 0.01, spread from the data. Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.apostle as A, research.wonder as W

def run(m1, S, E, adx=20, k=2.0, rlo=30, sl=5.0, tp='mid', minmove=2.0, skip=(15, 23)):
    m5 = m1.resample('5min', label='left', closed='left').agg(dict(o='first', h='max', l='min', c='last', sp='first')).dropna()
    O, H, L, C, SP = (m5[x].to_numpy() for x in ('o', 'h', 'l', 'c', 'sp')); t5 = m5.index; n = len(O)
    mid = pd.Series(C).rolling(20).mean().to_numpy(); sd = pd.Series(C).rolling(20).std(ddof=0).to_numpy()
    up, lo = mid + k * sd, mid - k * sd; r = W.rsi(C)
    b15 = m1.resample('15min', label='left', closed='left').agg(dict(o='first', h='max', l='min', c='last')).dropna()
    ad = pd.Series(A.indicators(b15)['adx'], index=b15.index + pd.Timedelta(minutes=15)).reindex(t5, method='ffill').to_numpy()
    mh, ml, ms = m1['h'].to_numpy(), m1['l'].to_numpy(), m1['sp'].to_numpy(); mt = m1.index
    st1 = np.searchsorted(mt.values, t5.values); out = []; busy = -1
    for i in range(30, n - 1):
        s = i - 1
        if st1[i] <= busy or np.isnan(ad[s]) or ad[s] >= adx or not (S <= str(t5[i]) < E) or t5[i].hour in skip: continue
        d = 1 if (C[s] < lo[s] and r[s] <= rlo) else (-1 if (C[s] > up[s] and r[s] >= 100 - rlo) else 0)
        if d == 0: continue
        e = O[i] + SP[i] if d == 1 else O[i]
        tgt = abs(mid[s] - e) if tp == 'mid' else float(tp)
        if tgt < minmove: continue
        stop, take = e - d * sl, e + d * tgt
        a0 = st1[i]
        seg_s = (ml[a0:] <= stop) if d == 1 else (mh[a0:] + ms[a0:] >= stop)
        seg_t = (mh[a0:] >= take) if d == 1 else (ml[a0:] + ms[a0:] <= take)
        ks = int(np.argmax(seg_s)) if seg_s.any() else 10**9; kt = int(np.argmax(seg_t)) if seg_t.any() else 10**9
        if ks == kt == 10**9: break
        if ks <= kt: out.append((t5[i], mt[a0 + ks], -sl)); busy = a0 + ks
        else: out.append((t5[i], mt[a0 + kt], tgt)); busy = a0 + kt
    return [(pd.Timestamp(a), pd.Timestamp(b), float(p) - 0.1) for a, b, p in out]   # $0.10 commission per trade
