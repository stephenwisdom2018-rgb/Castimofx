"""Owner 23 Dec: compare COME-BACK only vs COME-BACK + CONTINUATION, Oct-Dec 2026, 0.01 lot ($1 per $1), TP $10 / SL $10,
entry at the close of the 5-minute break candle (step 5), $0.20 spread, stop+target in one candle = loss, 1 day max.
Come-back = wick-only break (closes back inside the line) + RSI14 M5 not stretched (> 40 in the break direction), trade back.
Continuation = body closes beyond the line + (RSI <= 35 in the break direction or the candle goes > half the box past it).
M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_m5/back_vs_cont.py"""
import sys; sys.path.insert(0, '.'); sys.path.insert(0, 'research'); sys.path.insert(0, 'research/owner_m5')
import structure1 as st, pandas as pd, numpy as np, picture_fresh as pf
from owner_ae15 import load
b = st.m5(load()); ix = b.index; o, h, l, c = (b[k].to_numpy() for k in ('open', 'high', 'low', 'close')); r5 = pf.rsi(c)
TP = SL = 10.0; SPREAD = 0.2


def trade(k, g):
    e = c[k]
    for t in range(k + 1, min(len(c), k + 288)):
        lose = (l[t] <= e - SL) if g == 1 else (h[t] >= e + SL); win = (h[t] >= e + TP) if g == 1 else (l[t] <= e - TP)
        if lose: return t, -SL - SPREAD
        if win: return t, TP - SPREAD
    t = min(len(c) - 1, k + 287); return t, (c[t] - e) * g - SPREAD


rows = []
for m in ('2026-10', '2026-11', '2026-12'):
    for s in st.find(b, m):
        d = s['d']; g = -d; L = s['low'][1]; R = abs(s['hi1'][1] - L); k = s['done']
        if R < 1: continue
        wick = (c[k] >= L) if d == 1 else (c[k] <= L); rsi = r5[k] if d == 1 else 100 - r5[k]
        poke = ((L - l[k]) if d == 1 else (h[k] - L)) / R
        if wick and rsi > 40: kind, side = 'come-back', -g
        elif not wick and (rsi <= 35 or poke > .5): kind, side = 'continuation', g
        else: continue
        t, p = trade(k, side); rows.append(dict(kind=kind, month=m, t0=k, t1=t, pnl=p, side=side))
T = pd.DataFrame(rows)


def minbal(df):
    """biggest drop of equity (closed + open, M5 lows/highs) from its peak, in $ at 0.01"""
    eq = np.zeros(len(c) + 1)
    for _, r in df.iterrows():
        k, t = int(r.t0), int(r.t1); g = int(r.side); e = c[k]
        worst = (l[k + 1:t + 1] - e) if g == 1 else (e - h[k + 1:t + 1])
        eq[k + 1:t + 1] += np.maximum(worst, -SL) - SPREAD
        eq[t + 1:] += r.pnl
    return round((np.maximum.accumulate(eq) - eq).max())


def stats(df):
    w = (df.pnl > 0).mean() * 100; cum = df.sort_values('t1').pnl.cumsum(); dd = (cum.cummax().clip(lower=0) - cum).max()
    run = mx = 0
    for p in df.sort_values('t1').pnl:
        run = run + 1 if p < 0 else 0; mx = max(mx, run)
    return len(df), round(df.pnl.sum()), round(w), round(dd), mx, minbal(df)


print('version | month | trades | profit | win% | closed drop | max losses in a row | min balance (open trades)')
for lab, sel in (('come-back only', T.kind == 'come-back'), ('come-back + continuation', T.kind.isin(['come-back', 'continuation'])), ('continuation only', T.kind == 'continuation')):
    for m in ('2026-10', '2026-11', '2026-12', 'all'):
        df = T[sel & ((T.month == m) | (m == 'all'))]
        print(lab, m, *stats(df))
