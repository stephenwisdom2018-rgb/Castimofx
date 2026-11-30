"""Owner (30 Nov 2026): first prove the zones work, then design TP/SL.
Lines = M5 RSI14 swing lows (<= 32) and highs (>= 70) (research/three_line.lines_m5), kept `life` days.
EVENT: price comes to a line from the other side (support from above, resistance from below) on M1.
From the line price we follow M1 and record which comes first: a BOUNCE of +X (back the way it came) or a BREAK of -Y
(through the line). Also the max bounce and max break within `hor` minutes.
FAKE lines (same lines moved by +-$off) give the chance level: if real lines bounce more often than fake ones,
the zones are real. 2026 only. One event per line per approach (a new approach needs price to leave by >= $leave)."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.three_line as T

def events(m1, LN, life, S, E, shift=0.0, leave=5.0, hor=240):
    h, l, c = m1['h'].to_numpy(), m1['l'].to_numpy(), m1['c'].to_numpy(); t = m1.index.values
    i0, i1 = np.searchsorted(t, np.datetime64(S)), np.searchsorted(t, np.datetime64(E))
    out = []
    for born, p in LN:
        x = p + shift; jb = np.searchsorted(t, np.datetime64(born)); je = min(np.searchsorted(t, np.datetime64(born + life)), i1)
        j = max(jb, i0); side = None
        while j < je:
            if side is None:                              # wait until price is clearly on one side
                if l[j] > x + leave: side = 1             # above: line is support
                elif h[j] < x - leave: side = -1          # below: line is resistance
                j += 1; continue
            if (side == 1 and l[j] <= x) or (side == -1 and h[j] >= x):
                k = min(j + hor, len(c))
                up = (h[j:k].max() - x) if side == 1 else (x - l[j:k].min())        # bounce size
                dn = (x - l[j:k].min()) if side == 1 else (h[j:k].max() - x)        # break size
                path_b = (h[j:k] - x) * side if side == 1 else (x - l[j:k])
                path_k = (x - l[j:k]) if side == 1 else (h[j:k] - x)
                out.append((t[j], side, up, dn, path_b, path_k))
                side = None; j = k if False else j + 1
                while j < je and abs(c[j] - x) < leave: j += 1   # must leave the line again
                continue
            j += 1
    return out

def first_hit(path_b, path_k, X, Y):
    a = np.argmax(path_b >= X) if (path_b >= X).any() else 10**9
    b = np.argmax(path_k >= Y) if (path_k >= Y).any() else 10**9
    if a == b == 10**9: return 0
    return 1 if a < b else -1
