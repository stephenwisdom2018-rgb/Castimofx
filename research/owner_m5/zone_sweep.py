"""Owner 24 Dec (taught on charts 23-24 Dec): BUY ZONE = price closes above the last swing high (line = that high) and makes a
higher high. In a buy zone ONLY buys: wait for price to SWEEP under the line, then a green engulfing (owner's: covers the whole
previous candle) after the sweep, then 3 green candles (any time later; the engulfing counts as the 1st when it touches the line),
the 3rd closing back ABOVE the line -> BUY, stop $1 under the sweep low, TP $10. Then wait for a new sweep. SELL ZONE = mirror
(close under the last swing low). A new zone replaces the old one.  M1_FILE=... python research/owner_m5/zone_sweep.py START END [PIV]"""
import sys
import numpy as np, pandas as pd
sys.path[:0] = ['.', 'research', 'research/owner_m5']
from owner_ae15 import load
import structure1 as st
A, B = sys.argv[1], sys.argv[2]; PIV = int(sys.argv[3]) if len(sys.argv) > 3 else 6; HH = float(sys.argv[4]) if len(sys.argv) > 4 else 5
b = st.m5(load()).loc[:B]; o, h, l, c = (b[k].to_numpy() for k in ('open', 'high', 'low', 'close')); ix = b.index; n = len(c)
def eng(k, x): return (c[k] > o[k] if x == 1 else c[k] < o[k]) and h[k] >= h[k - 1] and l[k] <= l[k - 1]
def col(k, x): return c[k] > o[k] if x == 1 else c[k] < o[k]
sh = sl_ = None; Z = None; SIG = []
for k in range(2 * PIV + 1, n):
    p = k - PIV
    if h[p] == h[p - PIV:p + PIV + 1].max(): sh = (h[p], p)
    if l[p] == l[p - PIV:p + PIV + 1].min(): sl_ = (l[p], p)
    # new zone: close past the last swing high / low
    if sh and c[k] > sh[0] and (Z is None or Z['x'] == -1 or Z['L'] != sh[0]) and (Z is None or Z['x'] == -1 or sh[0] > Z['L']):
        Z = dict(x=1, L=sh[0], Lk=sh[1], swept=None, eb=None, ext=None, hh=False); sh = None
    elif sl_ and c[k] < sl_[0] and (Z is None or Z['x'] == 1 or sl_[0] < Z['L']):
        Z = dict(x=-1, L=sl_[0], Lk=sl_[1], swept=None, eb=None, ext=None, hh=False); sl_ = None
    if Z is None: continue
    x, L = Z['x'], Z['L']
    if not Z['hh']:                      # first the higher high: price runs HH $ past the line
        if (h[k] - L if x == 1 else L - l[k]) >= HH: Z['hh'] = True
        continue
    if Z['swept'] is None:
        if (x == 1 and l[k] < L) or (x == -1 and h[k] > L): Z['swept'] = k; Z['ext'] = l[k] if x == 1 else h[k]
        else: continue
    Z['ext'] = min(Z['ext'], l[k]) if x == 1 else max(Z['ext'], h[k])
    if eng(k, x): Z['eb'] = k; Z['eb_at'] = (h[k] >= L) if x == 1 else (l[k] <= L)
    e = Z['eb']
    if e is not None and k >= e + (2 if Z['eb_at'] else 3) and col(k, x) and col(k - 1, x) and col(k - 2, x) and ((c[k] > L) if x == 1 else (c[k] < L)):
        E = c[k]; stp = Z['ext'] - x; res = 'open'
        for j in range(k + 1, n):
            if (l[j] <= stp) if x == 1 else (h[j] >= stp): res = 'STOP'; break
            if (h[j] >= E + 10) if x == 1 else (l[j] <= E - 10): res = 'TP'; break
        if ix[k] >= pd.Timestamp(A): SIG.append((ix[k], 'BUY' if x == 1 else 'SELL', round(E, 2), round(L, 2), ix[Z['Lk']], ix[e], round(stp, 2), res))
        Z['swept'] = None; Z['eb'] = None
for s in SIG: print(f"{s[0]:%d %b %H:%M} {s[1]} at {s[2]} | line {s[3]} ({s[4]:%d %H:%M}) | eng {s[5]:%H:%M} | stop {s[6]} | {s[7]}")
