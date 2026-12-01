"""Owner idea (1 Dec 2026), M1 chart, drawing "Buy set up" (SELL = mirror). Swings from M1 RSI14 (low swing = lowest low
from RSI <= 30 until RSI >= 70; high swing = highest high from RSI >= 70 until RSI <= 30; owner_levels.make_lines).
A low, B high (= THE LINE), C low below A, D = break up through B, E high above B. F = pullback after E that goes UNDER
the B line with RSI <= 30. BUY when price comes back up to the B line (entry = B). Cancel if price goes below C first.
Owner 1 Dec: if RSI <= 30 was ALREADY met in the retracement when price first reaches the B line, buy AT the line then
(before F); otherwise wait for F and buy on the return to the line.
ZONE CHECK ONLY (no stop/target yet): from the entry, does +X come before -X (M1)?"""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.wonder as W, research.owner_levels as O

def setups(m1, S, E, max_h=24):
    b = O.bars(m1, 1); sw = O.make_lines(b); r = W.rsi(b.c.to_numpy())
    h, l, sp = b.h.to_numpy(), b.l.to_numpy(), m1.sp.reindex(b.index).fillna(0).to_numpy(); t = b.index
    out = []; S, E = pd.Timestamp(S), pd.Timestamp(E)
    for k in range(3, len(sw)):
        A, B, C, Ee = sw[k - 3], sw[k - 2], sw[k - 1], sw[k]
        if Ee[0] == 'high':                              # BUY: A low, B high, C low < A, E high > B
            d = 1; ok = A[0] == 'low' and C[1] < A[1] and Ee[1] > B[1]
        else:                                            # SELL mirror: A high, B low, C high > A, E low < B
            d = -1; ok = A[0] == 'high' and C[1] > A[1] and Ee[1] < B[1]
        if not ok or not (S <= Ee[2] < E): continue
        line, cc = B[1], C[1]
        j = t.searchsorted(Ee[2]) + 1; j_end = min(j + max_h * 60, len(t)); under = rsi_ok = False
        while j < j_end:
            if (d == 1 and l[j] < cc) or (d == -1 and h[j] > cc): break          # broke C: cancel
            if not under and ((d == 1 and l[j] + sp[j] <= line) or (d == -1 and h[j] >= line)):
                if rsi_ok:                                   # RSI already met in the retracement: buy AT the line
                    out.append(dict(A=A[2], B=B[2], C=C[2], E=Ee[2], line=round(line, 2), entry_t=t[j], d=d, how='at line'))
                    break
                under = True; j += 1; continue               # else wait for F (RSI) and the return to the line
            if (d == 1 and r[j] <= 30) or (d == -1 and r[j] >= 70): rsi_ok = True
            if under and rsi_ok and ((d == 1 and h[j] + sp[j] >= line) or (d == -1 and l[j] <= line)):
                if (d == 1 and r[j] <= 30) or (d == -1 and r[j] >= 70):  # still at the F bottom: wait for the return
                    j += 1; continue
                out.append(dict(A=A[2], B=B[2], C=C[2], E=Ee[2], line=round(line, 2), entry_t=t[j], d=d, how='after F'))
                break
            j += 1
    return out

def first_hit(m1, t, e, d, X):
    mh, ml, ms, mt = m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.index
    j = mt.searchsorted(t)
    up = (mh[j + 1:] - e) if d == 1 else (e - ml[j + 1:] - ms[j + 1:])
    dn = (e - ml[j + 1:]) if d == 1 else (mh[j + 1:] + ms[j + 1:] - e)
    a = np.argmax(up >= X) if (up >= X).any() else 10**9; b = np.argmax(dn >= X) if (dn >= X).any() else 10**9
    return None if a == b == 10**9 else a < b
