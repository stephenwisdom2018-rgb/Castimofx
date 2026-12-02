"""Owner (2 Dec 2026): start a $100 account with MIN and switch more engines on as the balance grows (lot stays 0.01).
Stages (closed balance at the moment of the entry):
   < $300   MIN: 3G-F main, main 32/68, fail-sell 32/68, FVG M15 - ONE trade at a time, no extra lot
   $300+    + main 38/62, main C>=0 (several trades at once allowed)
   $500+    + fail-sell, fail-sell 38/62, A-C break E, A-C break B
   $700+    + order block M5
   $1,000+  + extra lot at +$15 (= MAX)
Trade lists: owner_af_mix3g.mix_gf (no extra lot / with extra lot); a trade with the extra lot uses the extra-lot result."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
# 2 Dec (owner: a $100 client on ANY day must win): under $300 = 3G-F + FVG M15 + main 32/68 (fail-sell 32/68 moved to $300)
# + stop the day after 1 losing trade (run(day_losses=1, rule_below=300)): 232 start days -> 0 blown, all end above $100.
STAGES = [(0, {'main 3G-F', 'main 32/68', 'fvg M15'}), (300, {'main 38/62', 'main C>=0', 'failC 32/68'}),
          (500, {'failC', 'failC 38/62', 'acE', 'acB'}), (700, {'ob M5'})]

def active(bal, stages=STAGES):
    s = set()
    for th, parts in stages:
        if bal >= th: s |= parts
    return s

def run(nopyr, pyr, start=100.0, S0=None, pyr_at=1000.0, serial_below=300.0, stages=STAGES, monthly=None, trades=None, day_stop=None, day_losses=None, rule_below=1e12, small=None, small_below=300.0):
    """small: trade list with small stops used for the MIN parts while the balance is under small_below."""
    skey = {} if small is None else {(r.t, r.part): r for r in small.itertuples()}
    """day_stop: no new trades after the day's closed result <= -day_stop; day_losses: after N losing trades that day."""
    """monthly: a dict filled with the closed balance at each month end."""
    nopyr = nopyr.sort_values('t'); key = {(r.t, r.part): r for r in pyr.itertuples()}
    if S0 is not None: nopyr = nopyr[nopyr.t >= pd.Timestamp(S0)]
    bal = start; openp = []; rows = []; closed_today = []; low = start; peak = start; dd = 0.0
    for r in nopyr.itertuples():
        if monthly is not None: monthly[r.t.strftime('%Y-%m')] = bal
        done = [x for x in openp if x[0] <= r.t]
        for x in done: bal += x[1]; closed_today.append((x[0], x[1]))
        openp = [x for x in openp if x[0] > r.t]
        peak = max(peak, bal)
        if r.part not in active(bal, stages): continue
        if (day_stop is not None or day_losses is not None) and bal < rule_below:
            dd_ = [x for x in closed_today if x[0].normalize() == r.t.normalize()]
            if day_stop is not None and sum(x[1] for x in dd_) <= -day_stop: continue
            if day_losses is not None and sum(1 for x in dd_ if x[1] < 0) >= day_losses: continue
        if bal < serial_below and openp: continue
        use = key.get((r.t, r.part)) if bal >= pyr_at else (skey.get((r.t, r.part)) if bal < small_below else None)
        pnl, out, worst = (use.pnl, use.out, use.worst) if use is not None else (r.pnl, r.out, r.worst)
        dd = max(dd, peak - (bal + worst + sum(min(0, y[2]) for y in openp))); low = min(low, bal + worst)
        if bal + worst <= 0: return dict(final=0, blown=True, low=0, dd=round(dd), trades=len(rows))
        openp.append((out, pnl, worst)); rows.append((r.t, pnl))
        if trades is not None: trades.append((r.t, out, pnl))
    for x in openp: bal += x[1]
    if monthly is not None: monthly['end'] = bal
    return dict(final=round(bal), blown=False, low=round(low), dd=round(dd), trades=len(rows))


def all_starts(nopyr, pyr, start=100.0, end='2026-11-26', **kw):
    """a client joins on EVERY trading day with `start`; result for each start (to `end`)."""
    days = pd.Series(nopyr.t.dt.normalize().unique()).sort_values(); out = []
    for d0 in days:
        tl = []; r = run(nopyr, pyr, start, S0=d0, trades=tl, **kw)
        t = pd.DataFrame(tl, columns=['t', 'out', 'pnl'])
        dd = t.groupby(t.out.dt.normalize()).pnl.sum() if len(t) else pd.Series(dtype=float)
        out.append(dict(day=d0, final=r['final'], blown=r['blown'], low=r['low'], green=int((dd > 0).sum()), red=int((dd < 0).sum())))
    return pd.DataFrame(out)
