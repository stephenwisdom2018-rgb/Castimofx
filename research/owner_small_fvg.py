"""Owner (2 Dec 2026): fix the losing months of a fresh $100 start (under $150 only FVG M15 trades).
Tests FVG variants on BOTH years (2026 Jan-Nov, 2025 Jan-Jul), one trade at a time, 0.01, skip hours 5,6,8,18:
trend filter (M15 EMA200 + H4 EMA50 = chosen 2 Dec), max risk, exits, timeframe. A rule is kept only if it helps in both years."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_af_run as R, research.owner_smc as SMC, research.owner_af_ideas as I
F = {2026: ('data/XAUUSDb_M1_2025-12_2026-11.csv', '2026-01-01', '2026-11-26'),
     2025: ('data/XAUUSDb_M1_2025-01_2025-08.csv', '2025-01-01', '2025-08-01')}

def trend(m, t, tf=15, n=200):
    c = m.c.resample(f'{tf}min').last().dropna(); e = c.ewm(span=n, adjust=False).mean().shift(1)
    return np.sign((c.shift(1) - e).reindex(t, method='ffill').to_numpy())

def sig(m, y, tf=15, rmax=30.0):
    f, S, E = F[y]; s = SMC.signals(m, S, E, kind='fvg', tf=tf, rmax=rmax)
    return s[~s.t.dt.hour.isin([5, 6, 8, 18])].reset_index(drop=True)
