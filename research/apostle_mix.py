"""Mix the owner's APOSTLE AI (research/apostle.py) with Chosen / +Both (tp80 lists, day rule, 0.01):
 (1) own engine: add APOSTLE's trades (M15 and H1, AI on);  (2) filter: keep our trades only when APOSTLE's trend agrees
 (M15 ribbon EMA100 +-1 ATR, or H1 EMA50 vs EMA200, both from CLOSED bars). Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
Y = sys.argv[1]
import numpy as np, pandas as pd
import research.tp80 as T, research.apostle as A

def ours(X, keep=None):
    X = sorted(x for x in X if T.S <= str(x[0]) < T.E and (keep is None or keep(x)))
    out = [(x[0],) + T.sim(*x, 1.0) for x in X]; kept = []; day = None
    for e, ex, p in sorted(out):
        if day != e.date(): day, taken, neg = e.date(), [], False
        cl = sum(q[2] for q in taken if q[1] <= e)
        if cl < 0: neg = True
        if cl >= 20 or (neg and cl >= 0): continue
        taken.append((e, ex, p)); kept.append((e, ex, p))
    return kept

def stats(X):
    s = pd.Series([q[2] for q in X], index=[q[1] for q in X]).sort_index()
    eq = s.cumsum().to_numpy(); mb = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
    return dict(Profit=round(s.sum()), Trades=len(s), Win=round(100 * (s > 0).mean()), MinBal=round(mb))

def weeks(X):
    s = pd.Series([q[2] for q in X], index=[q[1] for q in X]).sort_index()
    return s.groupby(s.index.normalize()).sum().reindex(pd.bdate_range(T.S, T.E), fill_value=0).resample('W-FRI').sum()

m1 = A.load()
A.TF = 15; AP15 = A.run(m1)
A.TF = 60; AP60 = A.run(m1); AP60n = A.run(m1, htf=False)
BEST5 = dict(line=150, band=1.5, sl=2.5, tp=0, trail=False, flip=True, htf=False, use_ai=False, maxside=12, minstr=55, minadx=0, hours=(1, 23), cooldown=1)
A.TF = 5; AP5 = A.run(m1, **BEST5); AP5s = A.run(m1, **dict(BEST5, maxside=3))
b = m1.resample('15min', label='left', closed='left').agg(dict(o='first', h='max', l='min', c='last')).dropna()
I = A.indicators(b); tr = np.zeros(len(b), int); st = 0
for i in range(len(b)):
    if np.isnan(I['atr'][i]): continue
    if I['c'][i] > I['ema'][i] + I['atr'][i]: st = 1
    elif I['c'][i] < I['ema'][i] - I['atr'][i]: st = -1
    tr[i] = st
rib = pd.Series(tr, index=b.index + pd.Timedelta(minutes=15))          # known at the bar close
H = m1['c'].resample('60min', label='left', closed='left').last().dropna()
hdir = pd.Series(np.sign(A.ema(H.to_numpy(), 50) - A.ema(H.to_numpy(), 200)), index=H.index + pd.Timedelta(minutes=60))
look = lambda S_, t: S_.asof(t)
for v in ('Chosen', '+Both'):
    X = T.V[v]; base = ours(X)
    print(Y, v, 'now', stats(base), flush=True)
    print(Y, v, '+ APOSTLE M15', stats(base + AP15), flush=True)
    print(Y, v, '+ APOSTLE H1', stats(base + AP60), flush=True)
    print(Y, v, '+ APOSTLE H1 no HTF', stats(base + AP60n), flush=True)
    print(Y, v, '+ APOSTLE M5 best', stats(base + AP5), flush=True)
    print(Y, v, '+ APOSTLE M5 max 3', stats(base + AP5s), flush=True)
    for nm, Z in (('M5 best', AP5), ('M5 max3', AP5s)):
        a, b = weeks(base), weeks(base + Z)
        print(Y, v, nm, 'WEEKS red', int((a < 0).sum()), '->', int((b < 0).sum()), 'red total', round(a[a < 0].sum()), '->', round(b[b < 0].sum()), flush=True)
    a, b = weeks(base), weeks(base + AP60n)
    print(Y, v, 'WEEKS red', int((a < 0).sum()), '->', int((b < 0).sum()), 'red total', round(a[a < 0].sum()), '->', round(b[b < 0].sum()),
          'worst', round(a.min()), '->', round(b.min()), flush=True)
    print(Y, v, 'WEEKLIST', [(str(k.date())[5:], round(x), round(y)) for (k, x), y in zip(a.items(), b.values)], flush=True)
    print(Y, v, 'filter ribbon M15', stats(ours(X, lambda x: look(rib, x[0]) == x[1])), flush=True)
    print(Y, v, 'filter H1 EMA50/200', stats(ours(X, lambda x: look(hdir, x[0]) == x[1])), flush=True)
