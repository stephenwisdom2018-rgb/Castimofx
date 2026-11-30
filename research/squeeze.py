"""New engine from the owner's straddle idea (30 Nov 2026): SQUEEZE BREAKOUT.
On TF bars: when the last N closed bars fit in a box no taller than `q` x ATR(14) (and between $minh and $maxh), place a
buy stop $0.10 above the box high and a sell stop $0.10 below the box low (one cancels the other). Stop: the other side
of the box ('box') or its middle ('mid'). Target rr x risk. Optional break-even at 1R. Orders live for `life` bars.
One trade at a time. Stops/targets on M1; inside a minute 'path' (candle order) or 'worst' (stop first).
0.01, $0.10 commission. Arg: none (used from scripts)."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd

def atr(h, l, c, n=14):
    pc = np.r_[c[0], c[:-1]]; tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    return pd.Series(tr).rolling(n).mean().to_numpy()

def run(m1, S, E, tf=5, N=12, q=1.5, minh=2.0, maxh=12.0, stop='box', rr=3.0, be=False, life=12, mode='worst',
        hours=None, comm=0.10):
    b = m1.resample(f'{tf}min', label='left', closed='left').agg(dict(o='first', h='max', l='min', c='last', sp='first')).dropna()
    H, L, C = b.h.to_numpy(), b.l.to_numpy(), b.c.to_numpy(); tb = b.index; A = atr(H, L, C)
    mo, mh, ml, mc, ms = (m1[k].to_numpy() for k in ('o', 'h', 'l', 'c', 'sp')); mt = m1.index
    st1 = np.searchsorted(mt.values, tb.values); nb = len(tb); out = []; busy = -1
    for i in range(N + 15, nb - 1):
        if st1[i] <= busy or not (S <= str(tb[i]) < E) or (hours and tb[i].hour not in hours): continue
        hi_, lo_ = H[i - N:i].max(), L[i - N:i].min(); ht = hi_ - lo_
        if np.isnan(A[i - 1]) or ht > q * A[i - 1] or ht < minh or ht > maxh: continue
        bs, ss = hi_ + 0.10, lo_ - 0.10
        if not (ss < mo[st1[i]] < bs): continue
        end = st1[min(i + life, nb - 1)]; pos = None; j = st1[i]
        while j < len(mo):
            s = ms[j]; pts = [mo[j], ml[j], mh[j], mc[j]] if mc[j] >= mo[j] else [mo[j], mh[j], ml[j], mc[j]]
            for a, b_ in zip(pts[:-1], pts[1:]):
                lo2, hi2 = min(a, b_), max(a, b_)
                if pos is None:
                    if j >= end: break
                    if b_ > a and hi2 + s >= bs:
                        e = bs; r = (e - (lo_ if stop == 'box' else (hi_ + lo_) / 2)); pos = dict(d=1, e=e, sl=e - r, tp=e + rr * r, r=r, t=mt[j])
                    elif b_ < a and lo2 <= ss:
                        e = ss; r = (hi_ if stop == 'box' else (hi_ + lo_) / 2) - e; pos = dict(d=-1, e=e, sl=e + r, tp=e - rr * r, r=r, t=mt[j])
                    if pos is None: continue
                d = pos['d']
                hit_sl = (lo2 <= pos['sl']) if d == 1 else (hi2 + s >= pos['sl'])
                hit_tp = (hi2 >= pos['tp']) if d == 1 else (lo2 + s <= pos['tp'])
                if mode == 'worst' and hit_sl: out.append((pos['t'], mt[j], (pos['sl'] - pos['e']) * d - comm)); pos = 'done'; break
                if (b_ - a) * d > 0:
                    if hit_tp: out.append((pos['t'], mt[j], rr * pos['r'] - comm)); pos = 'done'; break
                    if be and ((hi2 if d == 1 else lo2 + s) - pos['e']) * d >= pos['r']:
                        pos['sl'] = max(pos['sl'], pos['e'] + 0.10) if d == 1 else min(pos['sl'], pos['e'] - 0.10)
                elif hit_sl: out.append((pos['t'], mt[j], (pos['sl'] - pos['e']) * d - comm)); pos = 'done'; break
            if pos == 'done': busy = j; break
            if pos is None and j >= end: busy = j; break
            j += 1
    return [(pd.Timestamp(a), pd.Timestamp(b), float(p)) for a, b, p in out]
