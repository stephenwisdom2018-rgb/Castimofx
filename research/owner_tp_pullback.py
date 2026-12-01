"""Owner (1 Dec 2026): after the BUY at the B line hits its take profit (+tp, before -tp), SELL the pullback right there
(at the take-profit price, next bar), back toward the B line. A-F setups from owner_af_more (M1, RSI 35/65, skip hours,
C >= $5 beyond A). Check the SELL: +X before -X (M1); also: back to the B line before the same $ against."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.apostle as A, research.owner_af_more as M, research.owner_abcdef as F

def tp_time(m1, t, e, d, X):
    mh, ml, mt = m1.h.to_numpy(), m1.l.to_numpy(), m1.index; j = mt.searchsorted(t) + 1
    up = (mh[j:] - e) * d if d == 1 else (e - ml[j:]); dn = (e - ml[j:]) if d == 1 else (mh[j:] - e)
    a = np.argmax(up >= X) if (up >= X).any() else 10**9; b = np.argmax(dn >= X) if (dn >= X).any() else 10**9
    return mt[j + a] if a < b else None

if __name__ == '__main__':
    for f, S, E in (('data/XAUUSDb_M1_2025-12_2026-11.csv', '2026-01-05', '2026-11-26'), ('data/XAUUSDb_M1_2025-01_2025-08.csv', '2025-01-07', '2025-08-01')):
        A.FILE = f; m1 = A.load(); st = M.setups(m1, S, E, lo=35, hi=65)
        for tp in (10, 20, 30):
            rows = []
            for r in st.itertuples():
                tt = tp_time(m1, r.t, r.line, r.d, tp)
                if tt is None: continue
                px = r.line + r.d * tp; dist = tp
                rows.append([F.first_hit(m1, tt, px, -r.d, X) for X in (5, 10, 20)] + [F.first_hit(m1, tt, px, -r.d, dist)])
            rows = np.array([[np.nan if x is None else float(x) for x in q] for q in rows])
            print(S[:4], f'buy TP ${tp}: wins {len(rows)} of {len(st)} | SELL pullback +5/+10/+20 first:',
                  [round(100 * np.nanmean(rows[:, i])) for i in range(3)], f'| back to B line before -${tp}:', round(100 * np.nanmean(rows[:, 3])), '%')
