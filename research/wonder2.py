"""WONDER improved (29 Nov 2026): keep the owner's signal ideas, drop the grid.
Direction: M5 RSI14 <= lo -> BUY until RSI >= hi (and the reverse), from CLOSED M5 bars.
Entry (next M5 open), mode:
  'sold'  : 3 soldiers = 3 bull non-doji M5 candles touching SMA10 and closing above it
  'chain' : soldiers -> a later candle sweeps their low -> close above the sweep low -> bull non-doji confirm (max 60 bars)
  'ma'    : any bull non-doji candle touching SMA10 and closing above it (1 soldier)
Stop: $1 beyond the soldiers' low (min `minsl`) or a fixed $ (`fsl`). Exit: target rr x risk, or at the opposite RSI
extreme (`hold`), and the stop. Max `maxside` trades open per side, `gap` $ between entries. Stops on M1. 0.01."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.apostle as A, research.wonder as W

def run(m1, S, E, mode='sold', lo=30, hi=70, rr=0, hold=True, minsl=3.0, fsl=0, maxside=3, gap=2.0, need_dir=True, maxbars=60):
    m5 = m1.resample('5min', label='left', closed='left').agg(dict(o='first', h='max', l='min', c='last', sp='first')).dropna()
    O, H, L, C, SP = (m5[k].to_numpy() for k in ('o', 'h', 'l', 'c', 'sp')); t5 = m5.index; n = len(O)
    r = W.rsi(C); ma = pd.Series(C).rolling(10).mean().to_numpy()
    mh, ml, ms = m1['h'].to_numpy(), m1['l'].to_numpy(), m1['sp'].to_numpy(); mt = m1.index
    st1 = np.searchsorted(mt.values, t5.values)
    doji = lambda k: (H[k] - L[k]) <= 0 or abs(C[k] - O[k]) < 0.15 * (H[k] - L[k])
    def sold(k, d):
        return ((C[k] > O[k]) if d == 1 else (C[k] < O[k])) and not doji(k) and L[k] <= ma[k] <= H[k] and \
               ((C[k] >= ma[k]) if d == 1 else (C[k] <= ma[k]))
    D = 0; ch = {1: [0, 0.0, 0.0, 0], -1: [0, 0.0, 0.0, 0]}; opn = []; out = []
    for i in range(30, n - 1):
        k = i - 1
        if np.isnan(r[k]) or np.isnan(ma[k]): continue
        if r[k] <= lo: D = 1
        elif r[k] >= hi: D = -1
        bid, ask = O[i], O[i] + SP[i]
        if hold:                                           # exit at the opposite RSI extreme
            keep = []
            for p in opn:
                if (p['d'] == 1 and r[k] >= hi) or (p['d'] == -1 and r[k] <= lo):
                    px = bid if p['d'] == 1 else ask; out.append((p['t'], t5[i], (px - p['e']) * p['d'])); continue
                keep.append(p)
            opn = keep
        for d in ((D,) if need_dir else (1, -1)):
            if d == 0: continue
            sig = False; lvl = None
            if mode == 'ma' and sold(k, d): sig, lvl = True, (L[k] if d == 1 else H[k])
            if mode == 'sold' and all(sold(j, d) for j in (k, k - 1, k - 2)):
                sig, lvl = True, (L[k - 2:k + 1].min() if d == 1 else H[k - 2:k + 1].max())
            if mode == 'chain':
                c = ch[d]
                if c[0] == 0:
                    if all(sold(j, d) for j in (k, k - 1, k - 2)): c[:] = [1, L[k - 2:k + 1].min() if d == 1 else H[k - 2:k + 1].max(), 0.0, 0]
                else:
                    c[3] += 1
                    if c[3] > maxbars: c[:] = [0, 0.0, 0.0, 0]
                    elif c[0] == 1 and ((L[k] < c[1]) if d == 1 else (H[k] > c[1])): c[0], c[2] = 2, (L[k] if d == 1 else H[k])
                    elif c[0] == 2 and ((C[k] > c[2]) if d == 1 else (C[k] < c[2])): c[0] = 3
                    elif c[0] == 3 and ((C[k] > O[k]) if d == 1 else (C[k] < O[k])) and not doji(k):
                        sig, lvl = True, c[2]; c[:] = [0, 0.0, 0.0, 0]
            if not sig or not (S <= str(t5[i]) < E): continue
            mine = [p for p in opn if p['d'] == d]
            e = ask if d == 1 else bid
            if len(mine) >= maxside or any(abs(e - p['e']) < gap for p in mine): continue
            risk = fsl if fsl else max(abs(e - lvl) + 1, minsl)
            opn.append(dict(t=t5[i], d=d, e=e, sl=e - d * risk, tp=(e + d * rr * risk) if rr else None))
        a0, a1 = st1[i], st1[i + 1]; keep = []
        for p in opn:
            seg = (ml[a0:a1] <= p['sl']) if p['d'] == 1 else (mh[a0:a1] + ms[a0:a1] >= p['sl'])
            tg = np.zeros(a1 - a0, bool)
            if p['tp'] is not None: tg = (mh[a0:a1] >= p['tp']) if p['d'] == 1 else (ml[a0:a1] + ms[a0:a1] <= p['tp'])
            ks = int(np.argmax(seg)) if seg.any() else 10**9; kt = int(np.argmax(tg)) if tg.any() else 10**9
            if ks < 10**9 and ks <= kt: out.append((p['t'], mt[a0 + ks], (p['sl'] - p['e']) * p['d'])); continue
            if kt < 10**9: out.append((p['t'], mt[a0 + kt], abs(p['tp'] - p['e']))); continue
            keep.append(p)
        opn = keep
    return sorted((pd.Timestamp(a), pd.Timestamp(b), float(c)) for a, b, c in out)
