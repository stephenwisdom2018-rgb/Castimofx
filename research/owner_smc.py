"""Owner (1 Dec 2026): more TECHNIQUES to mix with the A-F engines: SMC / price action / supply-demand / order blocks.
Structure from fractal pivots (k candles each side, known k candles later) on a `tf`-minute chart. BUY side (SELL mirrors):
  ob    : bullish BREAK OF STRUCTURE (close above the last pivot high); ORDER BLOCK = the last red candle of the leg from the
          last pivot low to the break. Limit BUY at the top of the order block, stop $1 under it.
  fvg   : same break; FAIR VALUE GAP = the last 3-candle gap in that leg (low[i] > high[i-2]). Limit BUY at the gap top,
          stop $1 under the gap bottom.
  sweep : LIQUIDITY SWEEP: a candle goes under the last pivot low (>= $0.5) and closes back above it -> BUY at the close,
          stop $1 under the sweep low.
  sd    : DEMAND ZONE = 2-4 small candles (range < 0.6 x 20-candle average) followed by a strong green candle
          (range >= 1.8 x average); limit BUY at the top of the base on the first return, stop $1 under the base.
Risk must be $3-$30. Zones live `life` candles. Exits by owner_af_run.sim (trail $15 after +$15, one trade at a time)."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_levels as O

def signals(m1, S, E, kind='ob', tf=5, k=3, life=48, rmin=3.0, rmax=30.0, skip=((12, 15),), fib=0.618):
    """kind 'fib' (2 Dec): after the break of structure, limit at the `fib` retracement of the leg, stop $1 past its start."""
    b = O.bars(m1, tf); o, h, l, c = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c')); t = b.index; n = len(b)
    sp = m1.sp.reindex(t).fillna(0).to_numpy(); rng = h - l; avg = pd.Series(rng).rolling(20).mean().to_numpy()
    S, E = pd.Timestamp(S), pd.Timestamp(E); out = []; ph = pl = None; phi = pli = None; zones = []
    ml, mh, mo, ms, mt = m1.l.to_numpy(), m1.h.to_numpy(), m1.o.to_numpy(), m1.sp.to_numpy(), m1.index
    for i in range(2 * k + 25, n - 1):
        p = i - k                                                    # pivot known at i
        if h[p] == h[p - k:p + k + 1].max(): ph, phi = h[p], p
        if l[p] == l[p - k:p + k + 1].min(): pl, pli = l[p], p
        new = []
        if kind in ('ob', 'fvg', 'fib') and ph is not None and pl is not None:
            for d, lvl, src in ((1, ph, pli), (-1, pl, phi)):
                if (c[i] - lvl) * d > 0 and (c[i - 1] - lvl) * d <= 0 and src is not None and src < i:
                    if kind == 'fib':                                # Fibonacci: limit at the `fib` retrace of the BOS leg
                        ext = max(h[src:i + 1]) if d == 1 else min(l[src:i + 1]); base = l[src] if d == 1 else h[src]
                        top = ext - d * fib * abs(ext - base); new.append((d, top, base - d * 1.0, i))
                    elif kind == 'ob':
                        reds = [q for q in range(src, i) if (c[q] - o[q]) * d < 0]
                        if reds: q = reds[-1]; top, bot = (h[q], l[q]) if d == 1 else (l[q], h[q]); new.append((d, top, bot - d * 1.0, i))
                    else:
                        gaps = [q for q in range(src + 2, i + 1) if (l[q] - h[q - 2]) * d > 0] if d == 1 else \
                               [q for q in range(src + 2, i + 1) if h[q] < l[q - 2]]
                        if gaps:
                            q = gaps[-1]; top, bot = (l[q], h[q - 2]) if d == 1 else (h[q], l[q - 2])
                            new.append((d, top, bot - d * 1.0, i))
        if kind == 'sd' and not np.isnan(avg[i]) and rng[i] >= 1.8 * avg[i]:
            d = 1 if c[i] > o[i] else -1
            for w in (4, 3, 2):
                base = range(i - w, i)
                if all(rng[q] < 0.6 * avg[i] for q in base):
                    top = max(h[q] for q in base) if d == 1 else min(l[q] for q in base)
                    bot = min(l[q] for q in base) if d == 1 else max(h[q] for q in base)
                    new.append((d, top, bot - d * 1.0, i)); break
        zones = [z for z in zones if i - z[3] <= life] + new
        if kind == 'sweep':
            for d, lvl in ((1, pl), (-1, ph)):
                if lvl is None: continue
                if (d == 1 and l[i] < lvl - 0.5 and c[i] > lvl) or (d == -1 and h[i] > lvl + 0.5 and c[i] < lvl):
                    e = c[i] + (sp[i] if d == 1 else 0); stp = (l[i] - 1) if d == 1 else (h[i] + 1)
                    tt = t[i] + pd.Timedelta(minutes=tf)
                    if rmin <= abs(e - stp) <= rmax and S <= tt < E and not any(a <= tt.hour <= z for a, z in skip):
                        out.append(dict(t=tt, d=d, e=e, stop=stp, line=lvl, how='sweep'))
                    if d == 1: pl = None
                    else: ph = None
            continue
        keep = []
        for z in zones:                                              # limit at the zone top on the first return
            d, top, stp, i0 = z
            if i == i0: keep.append(z); continue
            if (d == 1 and l[i] + sp[i] <= top) or (d == -1 and h[i] >= top):
                j0, j1 = mt.searchsorted(t[i]), mt.searchsorted(t[i] + pd.Timedelta(minutes=tf))
                hit = [q for q in range(j0, j1) if (d == 1 and ml[q] + ms[q] <= top) or (d == -1 and mh[q] >= top)]
                if hit:                                              # the real M1 fill candle (stop may hit in it: counted by sim)
                    q = hit[0]; e = min(top, mo[q] + ms[q]) if d == 1 else max(top, mo[q])
                    if rmin <= abs(e - stp) <= rmax and S <= mt[q] < E and not any(a <= mt[q].hour <= zz for a, zz in skip):
                        out.append(dict(t=mt[q], d=d, e=e, stop=stp, line=top, how=kind))
                continue
            keep.append(z)
        zones = keep
    return pd.DataFrame(out)
