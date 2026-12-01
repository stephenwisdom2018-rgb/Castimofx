"""Owner (1 Dec 2026): cut the losing days so the mix can run on a $200 (even $100) account at 0.01.
Safe balance = 1.5 x the biggest drop with open trades. Start: full mix (skip 08/18) 2026 +$7,376, min $771.
Levers: which parts, pyramid on/off, max trades open at once, day stop (no new trades after -$X closed that day)."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
P = '/tmp/claude-0/-home-user-Castimofx/bb4daf09-92ef-5dc5-8860-591d9d13dcd4/scratchpad/'

def apply(t, max_open=None, day_stop=None):
    t = t.sort_values('t').reset_index(drop=True); keep = []; opn = []; day = None; dsum = 0.0; closed = []
    for i, r in t.iterrows():
        if r.t.normalize() != day: day = r.t.normalize(); closed_today = []
        opn = [x for x in opn if t.at[x, 'out'] > r.t]
        if max_open is not None and len(opn) >= max_open: continue
        if day_stop is not None:
            done = [t.at[x, 'pnl'] for x in keep if t.at[x, 'out'] <= r.t and t.at[x, 'out'].normalize() == day]
            if sum(done) <= -day_stop: continue
        keep.append(i); opn.append(i)
    return t.loc[keep]

def dd(t):
    """biggest drop incl. open trades: peak closed equity - (closed equity + worst of the open trades), event by event"""
    ev = sorted([(r.out, r.pnl) for r in t.itertuples()]); times = [e[0] for e in ev]; cum = np.cumsum([e[1] for e in ev])
    peak = 0.0; worst = 0.0; T = t.sort_values('t')
    for r in T.itertuples():
        k = np.searchsorted(times, r.t, side='right'); c0 = cum[k - 1] if k else 0.0; peak = max(peak, c0 if k else 0.0)
        o = T[(T.t <= r.t) & (T.out > r.t)].worst.sum(); worst = max(worst, peak - (c0 + o))
    return worst

def report(t):
    d = t.groupby(t.out.dt.normalize()).pnl.sum()
    return dict(net=round(t.pnl.sum()), min_bal=round(dd(t)), worst_day=round(d.min()), red_days=int((d < 0).sum()), green=int((d > 0).sum()), avg_red=round(d[d < 0].mean(), 1))

def serial(t, day_stop=None):
    """fast: one trade at a time over all parts (entry order), optional day stop on closed P&L."""
    t = t.sort_values('t'); keep = []; busy = pd.Timestamp(0); day = None; dsum = 0.0; pend = []
    for r in t.itertuples():
        if r.t < busy: continue
        d = r.t.normalize()
        if d != day: day = d; dsum = 0.0
        if day_stop is not None and dsum <= -day_stop: continue
        keep.append(r.Index); busy = r.out
        if r.out.normalize() == day: dsum += r.pnl
    return t.loc[keep]

def dd1(t):
    """biggest drop for ONE-trade-at-a-time lists: peak closed equity - (closed + this trade's worst)."""
    t = t.sort_values('t'); eq = 0.0; peak = 0.0; worst = 0.0
    for r in t.itertuples():
        worst = max(worst, peak - (eq + r.worst)); eq += r.pnl; peak = max(peak, eq)
    return worst
