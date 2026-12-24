"""Owner 24 Dec: at the zone line, ABOVE the line we only BUY, BELOW the line we only SELL.
Buy = green engulfing (owner's) then 3 green candles (any time later; the engulfing counts as the 1st when it touches the line),
the 3rd close above the line. Sell = mirror below the line. One trade at a time, TP $10, stop $10. Zones = simple_signs segments
(NEWZONE=1: a close past the far level makes it the new line). Prints every trade of the period."""
import os, sys, contextlib, io
import numpy as np, pandas as pd
sys.path[:0] = ['.', 'research', 'research/owner_m5']
SL = float(os.environ.get('SL', 10)); TP = float(os.environ.get('TP', 10))
with contextlib.redirect_stdout(io.StringIO()):
    import simple_signs as ss
o, h, l, c, ix, S = ss.o, ss.h, ss.l, ss.c, ss.ix, ss.S
Z = []
for n, s in enumerate(S):
    z0_ = s['done']; z1_ = S[n + 1]['done'] if n + 1 < len(S) else len(c) - 1
    for (g, L, z0, z1) in ss.segments(s, z0_, z1_): Z.append((z0, z1, L))
Z.sort(); M0 = pd.Timestamp(sys.argv[1]); M1 = M0 + pd.offsets.MonthBegin(1)
zone_at = {}
for z0, z1, L in Z:
    for k in range(z0 + 1, z1 + 1): zone_at[k] = (L, z0)        # later zones overwrite: the latest zone rules
def eng(k, x): return (c[k] > o[k] if x == 1 else c[k] < o[k]) and h[k] >= h[k - 1] and l[k] <= l[k - 1]
def col(k, x): return c[k] > o[k] if x == 1 else c[k] < o[k]
tr = None; eb = {1: None, -1: None}; cur = None; LOG = []; eq = 0.0; EQ = []
k0 = int(ix.searchsorted(M0)); k1 = int(ix.searchsorted(M1)) - 1
for k in range(k0, len(c)):
    if tr:
        e, x, t0 = tr
        if (l[k] <= e - SL) if x == 1 else (h[k] >= e + SL): eq -= SL + 0.2; LOG.append((t0, x, e, 'STOP')); tr = None
        elif (h[k] >= e + TP) if x == 1 else (l[k] <= e - TP): eq += TP - 0.2; LOG.append((t0, x, e, 'TP')); tr = None
    if k > k1:
        if tr is None: break
        continue
    z = zone_at.get(k)
    if z is None: continue
    if z != cur: cur = z; eb = {1: None, -1: None}
    L = z[0]
    for x in (1, -1):
        # owner 24 Dec: the ENGULFING decides: above the line (or touching it) a green one, below (or touching) a red one
        if eng(k, x) and ((h[k] >= L) if x == 1 else (l[k] <= L)): eb[x] = (k, (h[k] >= L and l[k] <= L))
        elif eb[x] and tr is None and k >= eb[x][0] + (2 if eb[x][1] else 3) and col(k, x) and col(k - 1, x) and col(k - 2, x):
            tr = (c[k], x, ix[k]); eb[x] = None; LOG_L = L
    EQ.append(eq)
E_ = np.array(EQ); dd = (np.maximum.accumulate(np.maximum(E_, 0)) - E_).max() if len(E_) else 0
for t0, x, e, r in LOG: print(f"{t0:%d %H:%M} {'BUY ' if x == 1 else 'SELL'} {e:.2f} {r}")
w = sum(r == 'TP' for *_, r in LOG); print(f"RES {M0:%b}: {eq:+.0f} trades {len(LOG)} TP {w} stop {len(LOG) - w} drop ${dd:.0f}")
# 24 Dec Dec 1-23: +93, 134 trades, 73 TP / 61 stop, drop $75 (TP10 SL10, one at a time). 23 Dec 08:35 buy not taken (price under that zone's line).
# v2 (engulfing position decides, 3rd close anywhere): Dec +75, 124 trades, 67 TP / 57 stop, drop $64.
