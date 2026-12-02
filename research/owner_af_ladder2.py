"""Owner (2 Dec 2026): "a $100 client cannot lose $98 before it starts gaining; clients look at daily things".
Same ladder as owner_af_ladder.run, plus brakes used while the closed balance is under `rule_below`:
  max_risk : skip a trade whose risk (stop distance in $ at 0.01) is above max_risk % of the balance
  shadow   : trade a part only if that part's last finished signal (taken or not) was a win
  day_losses: stop for the day after N losing trades (as before)"""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import pandas as pd
from research.owner_af_ladder import active, STAGES

def run(nopyr, pyr, start=100.0, S0=None, pyr_at=1000.0, serial_below=300.0, stages=STAGES, day_losses=1, rule_below=300.0,
        max_risk=None, shadow=False, trades=None, week_stop=None, day_stop=None, floor=None, floor_parts=('fvg M15',)):
    nopyr = nopyr.sort_values('t'); key = {(r.t, r.part): r for r in pyr.itertuples()}
    if S0 is not None: nopyr = nopyr[nopyr.t >= pd.Timestamp(S0)]
    bal = start; openp = []; closed = []; low = start; peak = start; dd = 0.0; n = 0
    sig = []; last = {}                                   # shadow: every signal (out, part, pnl)
    for r in nopyr.itertuples():
        done = [x for x in openp if x[0] <= r.t]
        for x in done: bal += x[1]; closed.append((x[0], x[1]))
        openp = [x for x in openp if x[0] > r.t]
        if shadow:
            for s in [s for s in sig if s[0] <= r.t]: last[s[1]] = s[2]
            sig = [s for s in sig if s[0] > r.t]; sig.append((r.out, r.part, r.pnl))
        peak = max(peak, bal)
        if r.part not in active(bal, stages): continue
        if bal < rule_below:
            if day_losses is not None and sum(1 for x in closed if x[0].normalize() == r.t.normalize() and x[1] < 0) >= day_losses: continue
            if week_stop is not None and sum(x[1] for x in closed if x[0].isocalendar()[:2] == r.t.isocalendar()[:2]) <= -week_stop: continue
            if day_stop is not None and sum(x[1] for x in closed if x[0].normalize() == r.t.normalize()) <= -day_stop: continue
            if floor is not None and bal < floor and r.part not in floor_parts: continue
            if max_risk is not None and r.risk > max_risk / 100 * bal: continue
            if shadow and last.get(r.part, 1) < 0: continue
        if bal < serial_below and openp: continue
        use = key.get((r.t, r.part)) if bal >= pyr_at else None
        pnl, out, worst = (use.pnl, use.out, use.worst) if use is not None else (r.pnl, r.out, r.worst)
        dd = max(dd, peak - (bal + worst + sum(min(0, y[2]) for y in openp))); low = min(low, bal + worst)
        if bal + worst <= 0: return dict(final=0, blown=True, low=0, dd=round(dd), trades=n)
        openp.append((out, pnl, worst)); n += 1
        if trades is not None: trades.append((r.t, out, pnl, r.part))
    for x in openp: bal += x[1]
    return dict(final=round(bal), blown=False, low=round(low), dd=round(dd), trades=n)

def all_starts(nopyr, pyr, start=100.0, **kw):
    days = pd.Series(nopyr.t.dt.normalize().unique()).sort_values()
    return pd.DataFrame([dict(day=d0, **run(nopyr, pyr, start, S0=d0, **kw)) for d0 in days])
