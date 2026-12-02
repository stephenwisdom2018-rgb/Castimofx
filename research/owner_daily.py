"""Owner (2 Dec 2026): a $100 client needs trades EVERY day (1-5 a day, e.g. win 3 lose 1, ~$10 each) so they see daily
profit. Search: entry sources on M5/M15 (FVG, order block, sweep, EMA20 pullback) traded only WITH the trend
(M15 EMA200 + H4 EMA50), small fixed targets/stops, one trade at a time, 0.01. Tested on 2026 Jan-Nov AND 2025 Jan-Jul."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_af_run as R, research.owner_smc as SMC, research.owner_af_ideas as I, research.owner_small_fvg as V
import research.owner_levels as O

def trend_ok(m, s):
    return (s.d == V.trend(m, s.t, 15, 200)) & (s.d == V.trend(m, s.t, 240, 50))

def pullback(m, S, E, tf=5, n=20):
    """price pulls back to the EMA20 on M5 and the candle closes back on the trend side -> enter at the next M1 open."""
    b = O.bars(m, tf); e = b.c.ewm(span=n, adjust=False).mean(); out = []
    up = (b.l <= e) & (b.c > e) & (b.c > b.o); dn = (b.h >= e) & (b.c < e) & (b.c < b.o)
    for d, msk in ((1, up), (-1, dn)):
        tt = b.index[msk.to_numpy()] + pd.Timedelta(minutes=tf)
        out.append(pd.DataFrame(dict(t=tt, d=d)))
    s = pd.concat(out); s = s[(s.t >= S) & (s.t < E)]
    j = m.index.searchsorted(s.t); j = j[j < len(m)]; s = s.iloc[:len(j)].copy(); s['t'] = m.index[j]
    s['e'] = m.o.to_numpy()[j] + np.where(s.d == 1, m.sp.to_numpy()[j], 0); s['stop'] = np.nan
    return s.sort_values('t').reset_index(drop=True)

def signals(m, y):
    f, S, E = V.F[y]; S, E = pd.Timestamp(S), pd.Timestamp(E); out = {}
    for kind, tf in (('fvg', 5), ('fvg', 15), ('ob', 5), ('sweep', 5)):
        out[f'{kind}{tf}'] = SMC.signals(m, S, E, kind=kind, tf=tf, skip=())
    out['pb5'] = pullback(m, S, E, 5); out['pb15'] = pullback(m, S, E, 15)
    return out

def report(m, s, **kw):
    r = R.sim(m, s, **kw)
    if not len(r): return None
    wd = pd.bdate_range(r.t.min().normalize(), r.t.max().normalize()); per = r.groupby(r.t.dt.date).size()
    mo = r.groupby(r.t.dt.month).pnl.sum()
    return dict(n=len(r), perday=round(len(r) / len(wd), 1), daysw=round(100 * len(per) / len(wd)), win=round(100 * (r.pnl > 0).mean()),
                net=round(r.pnl.sum()), red_m=int((mo < 0).sum()), months=len(mo)), r
