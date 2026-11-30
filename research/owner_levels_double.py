"""Owner (30 Nov): if an M5 trade loses and M15 then gives a signal in the SAME direction at the SAME line -> take it with
DOUBLE lot. Base = run 5 signals. M15 re-entry: 3 same-colour M15 candles, 1st touches the line (+-$1) and the MA,
through/above (buy) or through/below (sell) the MA, within 12 h after the stop. One trade at a time. 0.01 base."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
sys.argv = ['x', '2026']
import research.apostle as A, research.owner_levels as O, pandas as pd, numpy as np
m1 = A.load(); mh, ml, ms, mt = m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.index
B15 = O.bars(m1, 15); df = pd.read_csv('research/owner_nov_signals_v5.csv', parse_dates=['time'])
def sim(t, d, e, SL, TP):
    j = mt.searchsorted(t); e = e + (ms[j] if d == 1 else 0); sl, tp = e - d * SL, e + d * TP
    hs = (ml[j:] <= sl) if d == 1 else (mh[j:] + ms[j:] >= sl); ht = (mh[j:] >= tp) if d == 1 else (ml[j:] + ms[j:] <= tp)
    a = int(np.argmax(hs)) if hs.any() else 10**9; b = int(np.argmax(ht)) if ht.any() else 10**9
    if a == b == 10**9: return None
    return (TP - 0.1 if b < a else -SL - 0.1), mt[j + min(a, b)]
def m15_again(line, d, t0, tol=1.0):
    b = B15.loc[t0:t0 + pd.Timedelta(hours=12)]; o, h, l, c, m = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c', 'ma')); ix = b.index
    for a in range(1, len(b) - 2):
        if not (l[a] - tol <= line <= h[a] + tol and l[a] <= m[a] <= h[a]): continue
        if not all((c[j] - o[j]) * d > 0 for j in range(a, a + 3)): continue
        if all((l[j] <= m[j] <= h[j]) or ((l[j] > m[j]) if d == 1 else (h[j] < m[j])) for j in range(a, a + 3)):
            return ix[a + 2] + pd.Timedelta(minutes=15), c[a + 2]
    return None
for SL, TP in ((10, 20), (12, 24), (15, 30), (10, 60), (15, 45)):
    for dbl in (False, True):
        busy = pd.Timestamp(0); pnl = []; n2 = w2 = 0
        for _, s in df.iterrows():
            if s.time < busy: continue
            d = 1 if s.side == 'BUY' else -1; r = sim(s.time, d, s.entry, SL, TP)
            if r is None: break
            pnl.append(r[0]); busy = r[1]
            if dbl and r[0] < 0:
                g = m15_again(s.line, d, r[1])
                if g:
                    r2 = sim(g[0], d, g[1], SL, TP)
                    if r2: pnl.append(2 * r2[0]); busy = r2[1]; n2 += 1; w2 += r2[0] > 0
        eq = np.cumsum(pnl); dd = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
        print(f'SL {SL} TP {TP}', 'with double M15' if dbl else 'no double      ', 'net', round(sum(pnl)), 'drop', round(dd), 'double trades', n2, 'won', w2, flush=True)
