"""Owner (1 Dec 2026): ALL further tests on MAY 2026 (goal: the mix at least +$100 in May). Day rules on the 4-part mix
(main, failC, acB, acE). Rules act in entry-time order on the trade lists (a skipped trade does not free its engine)."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_af_mix as X, research.owner_af_ideas as I

def day_rule(t, max_losses=None, max_loss=None, per_part=None):
    """skip new trades for the rest of the day after `max_losses` closed losses (all parts) or a day loss of `max_loss` $,
    or after `per_part` losses in a row in that part. Only trades CLOSED before the new entry count."""
    t = t.sort_values('t').reset_index(drop=True); keep = []
    for i, r in t.iterrows():
        day = r.t.normalize(); done = t.loc[keep]; done = done[(done.out <= r.t) & (done.out.dt.normalize() == day)]
        if max_losses is not None and (done.pnl < 0).sum() >= max_losses: continue
        if max_loss is not None and done.pnl.sum() <= -max_loss: continue
        if per_part is not None:
            p = done[done.part == r.part].sort_values('out').pnl.to_numpy(); run = 0
            for x in p[::-1]:
                if x < 0: run += 1
                else: break
            if run >= per_part: continue
        keep.append(i)
    return t.loc[keep]

if __name__ == '__main__':
    m = I.load('data/XAUUSDb_M1_2025-12_2026-11.csv'); E = X.engines(m, '2026-01-05', '2026-11-26')
    allt = pd.concat([t.assign(part=k) for k, t in E.items() if k != 'rebuy'], ignore_index=True)
    def show(name, t):
        may = t[(t.t >= '2026-05-01') & (t.t < '2026-06-01')]
        print(f'{name:34s} May {round(may.pnl.sum()):+5d} ({len(may)})  | rest of 2026 {round(t[~t.index.isin(may.index)].pnl.sum()):+6d}  min bal {X.combo([t])["min_bal"]}')
    show('mix (now)', allt)
    for k in (2, 3): show(f'pause each part after {k} losses/day', day_rule(allt, per_part=k))
    for k in (2, 3, 4): show(f'stop all after {k} losses/day', day_rule(allt, max_losses=k))
    for x in (40, 60, 90): show(f'stop all after -${x} day', day_rule(allt, max_loss=x))
