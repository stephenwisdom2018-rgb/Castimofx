"""Owner 24 Dec: 'better entries'. Which entry conditions lose? Ladder-C engines (main, chain, M5, 3-green) from the
corrected 2026 list (research/mix_mid_2026.csv: d, e). Features at the entry minute (known then): hour, weekday,
M15 ATR, with/against M15 EMA200 and H1 EMA50 trend, M15 RSI, distance from the day's open, 4h move. PF per bucket."""
import sys, os
os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
sys.argv = sys.argv[:1]
import research.owner_af_ideas as I
F = os.environ.get('EQ_LIST') or 'research/mix_mid_2026.csv'
DATA = os.environ.get('EQ_DATA') or 'data/XAUUSDb_M1_2025-12_2026-12.csv'
T = pd.read_csv(F, parse_dates=['t', 'out'])
m = I.load(DATA)
def rsi(c, n=14):
    d = c.diff(); u = d.clip(lower=0).ewm(alpha=1 / n).mean(); v = (-d.clip(upper=0)).ewm(alpha=1 / n).mean(); return 100 - 100 / (1 + u / v)
m15 = m.resample('15min').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
h1 = m.resample('1h').agg({'c': 'last'}).dropna()
feat = pd.DataFrame(index=m15.index)
feat['atr'] = (m15.h - m15.l).rolling(14).mean(); feat['ema200'] = m15.c.ewm(span=200).mean(); feat['rsi'] = rsi(m15.c)
feat['c'] = m15.c; feat['mv4h'] = m15.c - m15.c.shift(16)
feat = feat.shift(1)                                   # only finished M15 bars
h1e = h1.c.ewm(span=50).mean().shift(1)
dop = m.o.groupby(m.index.normalize()).first()
def at(s, t): return s.asof(t)
rows = []
for r in T.itertuples():
    f = feat.asof(r.t); d = r.d
    rows.append(dict(hour=r.t.hour, wd=r.t.day_name()[:3], atr=f.atr, trend15=int(np.sign(f.c - f.ema200) == d),
                     trend1h=int(np.sign(f.c - at(h1e, r.t)) == d), rsi=f.rsi if d == 1 else 100 - f.rsi,
                     fromopen=(r.e - dop.asof(r.t.normalize())) * d, mv4h=f.mv4h * d))
X = pd.concat([T.reset_index(drop=True), pd.DataFrame(rows)], axis=1)
X.to_csv(F.replace('.csv', '_feat.csv'), index=False)
def pf(s): return round(s[s > 0].sum() / -s[s < 0].sum(), 2) if (s < 0).any() else 9
def show(col, bins=None):
    g = X.groupby(pd.qcut(X[col], bins, duplicates='drop') if bins else X[col])
    print(f'--- {col}'); print(pd.DataFrame({'n': g.pnl.size(), 'net': g.pnl.sum().round(), 'PF': g.pnl.apply(pf)}).to_string())
for c in ('trend15', 'trend1h', 'wd'): show(c)
for c in ('atr', 'rsi', 'fromopen', 'mv4h'): show(c, 5)
