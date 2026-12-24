"""Owner 24 Dec: the LINE is the most recent swing low / high (M5 pivot, PIV bars each side). Price SWEEPS past it, then the
owner's engulfing touching the line or back across it, then 3 candles of that colour (any time later, the engulfing counts as
the 1st when it is at the line); the 3rd close must be back across the line -> trade back the other way.
Sweep below a swing low -> BUY; sweep above a swing high -> SELL. Stop just beyond the sweep extreme ($1). Prints the signals.
M1_FILE=... python research/owner_m5/sweep_line.py START END [PIV]"""
import sys, os
import numpy as np
sys.path[:0] = ['.', 'research', 'research/owner_m5']
from owner_ae15 import load
import structure1 as st
A, B = sys.argv[1], sys.argv[2]; PIV = int(sys.argv[3]) if len(sys.argv) > 3 else 6
b = st.m5(load()); b = b.loc[:B]; o, h, l, c = (b[k].to_numpy() for k in ('open', 'high', 'low', 'close')); ix = b.index; n = len(c)
def eng(k, x): return (c[k] > o[k] if x == 1 else c[k] < o[k]) and h[k] >= h[k - 1] and l[k] <= l[k - 1]
def col(k, x): return c[k] > o[k] if x == 1 else c[k] < o[k]
SIG = []
for x in (1, -1):                 # x = trade side: BUY after a sweep of a swing LOW
    line = None; swept = None; eb = None; ext = None
    for k in range(2 * PIV, n):
        p = k - PIV                # pivot confirmed PIV bars later
        lo = l[p - PIV:p + PIV + 1].min() if x == 1 else h[p - PIV:p + PIV + 1].max()
        if (x == 1 and l[p] == lo) or (x == -1 and h[p] == lo):
            if swept is None: line = l[p] if x == 1 else h[p]; lk = p; eb = None
        if line is None: continue
        if swept is None and ((x == 1 and l[k] < line) or (x == -1 and h[k] > line)): swept = k; ext = l[k] if x == 1 else h[k]
        if swept is None: continue
        ext = min(ext, l[k]) if x == 1 else max(ext, h[k])
        at = (h[k] >= line) if x == 1 else (l[k] <= line)
        if eng(k, x) and k >= swept: eb = k; eb_at = at
        if eb is not None and k >= eb + (2 if eb_at else 3) and col(k, x) and col(k - 1, x) and col(k - 2, x) and \
                ((c[k] > line) if x == 1 else (c[k] < line)):
            if ix[k] >= __import__('pandas').Timestamp(A):
                SIG.append((ix[k], 'BUY' if x == 1 else 'SELL', round(c[k], 2), round(line, 2), ix[lk], ix[eb], round(ext - x, 2)))
            line = None; swept = None; eb = None
        elif swept is not None and k - swept > 288: line = None; swept = None; eb = None     # sweep older than a day: drop
for s in sorted(SIG): print(f"{s[0]:%d %b %H:%M} {s[1]} at {s[2]} | line {s[3]} ({s[4]:%d %H:%M}) | engulfing {s[5]:%H:%M} | stop {s[6]}")
