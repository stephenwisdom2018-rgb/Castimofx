"""Owner (29 Nov): EA v1.29 (one-by-one ladder, small legs always) from $100, weekly: flat 0.01 vs the bot's lot plan.
Closed trades. Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import pandas as pd
import research.ladder_daily as LDD, research.day_stop as DS

if __name__ == '__main__':
    out = {}
    for name, mu in (('flat', 1), ('plan', 100)):
        d, bal = LDD.daily(100, 'stepsboth', maxu=mu)
        out[name] = (d.resample('W-FRI').sum(), bal.resample('W-FRI').last(), d)
    for w in out['flat'][0].index:
        print(DS.Y, 'W', str(w.date()), round(out['flat'][0][w]), round(out['flat'][1][w]), round(out['plan'][0][w]), round(out['plan'][1][w]), flush=True)
    for name in ('flat', 'plan'):
        wk, b, d = out[name]
        print(DS.Y, 'TOT', name, dict(end=round(b.iloc[-1]), green_w=int((wk > 0).sum()), red_w=int((wk < 0).sum()), best_w=round(wk.max()),
              worst_w=round(wk.min()), low=round(min(100, b.min())), worst_d=round(d.min())), flush=True)
