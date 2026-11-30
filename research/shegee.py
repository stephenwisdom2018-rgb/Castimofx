"""Owner's SHEGEE COPY v1.02 C (30 Nov 2026) on M1 bars, 0.01, $0.10 commission per trade.
When flat: buy stop at ask + $1.50 and sell stop at bid - $1.50 (first one filled wins, the other is deleted). Stop $2.50,
target $15, at +$5 the stop goes to entry + $0.10, beyond +$8 it trails $3 behind the best price. One trade at a time.
Pendings are deleted when price is more than $6 away; spread filter $0.80. Inside an M1 candle the path is
O -> L -> H -> C for a green candle and O -> H -> L -> C for a red one ('path'), or always the worst order ('worst').
This is only an approximation: with a $2.50 stop, the true order of ticks inside a minute matters a lot."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd

def run(m1, S, E, gap=1.5, sl=2.5, tp=15.0, be=5.0, trail=3.0, maxd=6.0, mode='path', comm=0.10, hours=None):
    o, h, l, c, sp = (m1[k].to_numpy() for k in ('o', 'h', 'l', 'c', 'sp')); t = m1.index; n = len(o)
    S_, E_ = np.searchsorted(t.values, np.datetime64(S)), np.searchsorted(t.values, np.datetime64(E))
    out = []; pos = None; pend = None
    for i in range(S_, min(E_, n)):
        s = sp[i]
        pts = [o[i], l[i], h[i], c[i]] if c[i] >= o[i] else [o[i], h[i], l[i], c[i]]
        if pos is None and pend is None and s <= 0.80 and (hours is None or t[i].hour in hours):
            pend = (o[i] + s + gap, o[i] - gap)                       # buy stop (ask), sell stop (bid)
        for a, b in zip(pts[:-1], pts[1:]):
            lo_, hi_ = min(a, b), max(a, b)
            if pos is None and pend is not None:
                bs, ss = pend
                if b > a and hi_ + s >= bs: pos = dict(d=1, e=bs, sl=bs - sl, best=bs, t=t[i]); pend = None
                elif b < a and lo_ <= ss: pos = dict(d=-1, e=ss, sl=ss + sl, best=ss, t=t[i]); pend = None
                elif abs(bs - (b + s)) > maxd and abs(ss - b) > maxd: pend = None
            if pos is None: continue
            d, e = pos['d'], pos['e']
            if mode == 'worst':                                       # stop checked first in every segment
                if (d == 1 and lo_ <= pos['sl']) or (d == -1 and hi_ + s >= pos['sl']):
                    out.append((pos['t'], t[i], (pos['sl'] - e) * d - comm)); pos = None; continue
            if (b - a) * d > 0:                                       # moving in our favour
                far = (hi_ if d == 1 else lo_ + s)
                if (far - e) * d >= tp: out.append((pos['t'], t[i], tp - comm)); pos = None; continue
                pos['best'] = max(pos['best'], far) if d == 1 else min(pos['best'], far)
                gain = (pos['best'] - e) * d
                if gain >= be: pos['sl'] = max(pos['sl'], e + 0.10) if d == 1 else min(pos['sl'], e - 0.10)
                if gain > be + trail: pos['sl'] = max(pos['sl'], pos['best'] - trail) if d == 1 else min(pos['sl'], pos['best'] + trail)
            else:                                                     # moving against us
                if (d == 1 and lo_ <= pos['sl']) or (d == -1 and hi_ + s >= pos['sl']):
                    out.append((pos['t'], t[i], (pos['sl'] - e) * d - comm)); pos = None
    return [(pd.Timestamp(a), pd.Timestamp(b), float(p)) for a, b, p in out]
