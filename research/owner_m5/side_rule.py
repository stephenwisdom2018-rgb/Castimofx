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
GAP = float(os.environ.get('GAP', 20)); CSL = float(os.environ.get('CSL', 0)); STOPZ = os.environ.get('STOPZ') == '1'; ZCAP = float(os.environ.get('ZCAP', 0)); MIND = float(os.environ.get('MIND', 0)); MAXD = float(os.environ.get('MAXD', 1e9)); RET = float(os.environ.get('RET', 0)); WAIT = None; nret = [0]; ZS = None; NP = int(os.environ.get('NP', 2)); SW = os.environ.get('SW', '0') == '1'
OPEN_END = []; FLK = []; T = []; pend = []; setx = None; E1 = None; eb = {1: None, -1: None}; cur = None; LOG = []; eq = 0.0; EQ = []; FL = []
k0 = int(ix.searchsorted(M0)); k1 = int(ix.searchsorted(M1)) - 1
def close_all(k, why):
    global eq, T, pend
    for e, x, tp, t0 in T: pl = (c[k] - e) * x - 0.2; eq += pl; LOG.append((t0, x, e, why, round(pl)))
    T = []; pend = []
for k in range(k0, len(c)):
    for pp in pend[:]:
        x = setx
        if (l[k] <= pp) if x == 1 else (h[k] >= pp):
            pend.remove(pp); T.append([pp, x, pp + (20 if T else 10) * x, ix[k]])
    for t in T[:]:
        e, x, tp, t0 = t
        if (h[k] >= tp) if x == 1 else (l[k] <= tp): eq += abs(tp - e) - 0.2; LOG.append((t0, x, e, 'TP', round(abs(tp - e)))); T.remove(t)
    if STOPZ and T and ((l[k] <= ZS) if setx == 1 else (h[k] >= ZS)):
        for e, x, tp, t0 in T: pl = (ZS - e) * x - 0.2; eq += pl; LOG.append((t0, x, e, 'STOP', round(pl)))
        T = []; pend = []
    if CSL and T and ((l[k] <= E1 - CSL) if setx == 1 else (h[k] >= E1 + CSL)):      # shared stop $CSL from entry 1
        for e, x, tp, t0 in T: pl = (E1 - CSL * x - e) * x - 0.2; eq += pl; LOG.append((t0, x, e, 'STOP', round(pl)))
        T = []; pend = []
    if setx is not None and E1 is not None and ((h[k] >= E1 + 50) if setx == 1 else (l[k] <= E1 - 50)): pend = []
    fl = sum(((l[k] if x == 1 else h[k]) - e) * x - 0.2 for e, x, tp, t0 in T)
    if RET and WAIT and not T and k <= k1 and ((l[k] <= WAIT[1]) if WAIT[0] == 1 else (h[k] >= WAIT[1])):
        x = WAIT[0]; e = WAIT[1]; setx = x; E1 = e; T = [[e, x, e + 10 * x, ix[k]]]; pend = [e - GAP * x * (i + 1) for i in range(NP)]; WAIT = None; nret[0] += 1
    if k == k1: OPEN_END = [(round(e, 2), x) for e, x, tp, t0 in T]
    if k > k1:
        if not T: break
        continue
    z = zone_at.get(k)
    if z is not None:
        if z != cur: cur = z; eb = {1: None, -1: None}
        L = z[0]
        for x in (1, -1):
            if eng(k, x) and ((h[k] >= L) if x == 1 else (l[k] <= L)): eb[x] = (k, (h[k] >= L and l[k] <= L))
            elif eb[x] and k >= eb[x][0] + (2 if eb[x][1] else 3) and col(k, x) and col(k - 1, x) and col(k - 2, x):
                if T and SW and x != setx: close_all(k, 'switch')
                if RET and WAIT and WAIT[0] != x: WAIT = None             # opposite confirmed: forget the waiting trade
                if RET and not T and (c[k] - L) * x > RET:                  # owner 24 Dec: too far from the line -> wait for the retrace
                    WAIT = (x, L + RET * x)
                elif not T and MIND <= abs(c[k] - L) <= MAXD:
                    setx = x; E1 = c[k]; T = [[c[k], x, c[k] + 10 * x, ix[k]]]; pend = [c[k] - GAP * x * (i + 1) for i in range(NP)]
                    if STOPZ:          # owner 24 Dec: stop just beyond the zone line (or the engulfing's far end if that is further), $1 buffer
                        e0 = eb[x][0]; ZS = (min(L, l[e0]) - 1) if x == 1 else (max(L, h[e0]) + 1)
                        if (c[k] - ZS) * x < 3: ZS = c[k] - 3 * x
                        if ZCAP and (c[k] - ZS) * x > ZCAP: ZS = c[k] - ZCAP * x      # cap the stop distance
                eb[x] = None
    EQ.append(eq + fl); FL.append(fl); FLK.append((k, [(round(e, 2), x) for e, x, tp, t0 in T], ZS))
E_ = np.array(EQ); dd = (np.maximum.accumulate(np.maximum(E_, 0)) - E_).max()
for t0, x, e, r, pl in LOG: print(f"{t0:%d %H:%M} {'BUY ' if x == 1 else 'SELL'} {e:.2f} {r} {pl:+d}")
kend = min(len(EQ) - 1, k1 - k0)
print(f"RES {M0:%b}: month end {EQ[kend]:+.0f} closed {sum(1 for *_, r, p in LOG)} TP {sum(r == 'TP' for *_, r, p in LOG)} stops {sum(r == 'STOP' for *_, r, p in LOG)} "
      f"retraced {nret[0]} open at month end {OPEN_END} max floating {-min(FL):.0f} drop ${dd:.0f}")
# v3 (24 Dec): + 2 pending limits $20 apart, no stop, old TP rule: Dec +686 (57 TPs, 0 losses closed, 1 open at data end), max floating -$238; with close on opposite confirm +75.

i_ = int(np.argmin(FL)); kk, tt, zs = FLK[i_]; print('MAXFLOAT', ix[kk], round(FL[i_]), tt, 'stop', zs)
# 24 Dec: entries up to $10 from the line (MAXD=10) + 3 positions $10 apart + shared $30 stop: Oct +871 (84 TP, 12 stopped, drop $110, max floating -$57); all entries +26.
# same plan: Nov -476 (drop $541), Dec +171 (drop $229), Mar +185 (drop $193) -> 4 months +751, max floating ~-$61.
# 2026 Jan-Dec same plan: -364/+208/+185/-313/+203/+118/-168/-84/+13/+871/-476/+171 = +364, 7 green / 5 red, worst month dip $541, max floating ~-$61.
# RET (owner 24 Dec: signal too far from the line -> wait for the retrace to line+RET, cancel if the opposite confirms), Nov: RET10 -351/-307, RET15 -185/-349, RET20 -537/-457 ($10 spacing+$30 stop / $20+$50).
# 2026 MAXD10 + $20 spacing (2 positions) + $40 stop: -218/+2/+170/-144/+50/+102/-176/+91/-52/+347/-150/+102 = +124, 7 green, worst dip $339 (vs $10/$30 +364, dip $541).
