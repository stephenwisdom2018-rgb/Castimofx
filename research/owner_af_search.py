"""Owner (1 Dec 2026): look for better A-F options on the CLEAN code. Each option is judged on three separate periods:
2026 Jan-Jun (search), 2026 Jul-Nov (check) and 2025 Jan-Jul (check). Money = owner_af_run.sim (0.01, $0.10 cost)."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.apostle as A, research.owner_af_more as M, research.owner_af_run as R
A.FILE = 'data/XAUUSDb_M1_2025-12_2026-11.csv'; m26 = A.load()
A.FILE = 'data/XAUUSDb_M1_2025-01_2025-08.csv'; m25 = A.load()

def ev(setkw=None, simkw=None, filt=None):
    setkw = {**dict(lo=35, hi=65, skip=((12, 15),)), **(setkw or {})}; simkw = simkw or dict(trail=15, arm=15)
    out = []
    for m1, S, E in ((m26, '2026-01-05', '2026-07-01'), (m26, '2026-07-01', '2026-11-26'), (m25, '2025-01-07', '2025-08-01')):
        st = M.setups(m1, S, E, **setkw)
        if filt is not None and len(st): st = st[filt(st, m1)]
        t = R.sim(m1, st, **simkw)
        out.append((len(t), round(t.pnl.sum()) if len(t) else 0, R.stats(t)['min_bal'] if len(t) else 0))
    return out

def show(name, r):
    print(f'{name:34s} 26H1 {r[0][0]:3d} {r[0][1]:+5d} | 26H2 {r[1][0]:3d} {r[1][1]:+5d} | 25 {r[2][0]:3d} {r[2][1]:+5d} | total {r[0][1]+r[1][1]+r[2][1]:+5d}')

if __name__ == '__main__':
    show('base (trail 15, stop 20)', ev())
    for sl in (10, 15, 25, 30): show(f'stop {sl}', ev(simkw=dict(sl=sl, trail=15, arm=15)))
    for tr, arm in ((10, 10), (20, 15), (15, 10), (10, 20)): show(f'trail {tr} arm {arm}', ev(simkw=dict(trail=tr, arm=arm)))
    for tp in (10, 20, 30): show(f'fixed TP {tp}', ev(simkw=dict(tp=tp)))
    show('at line only', ev(filt=lambda s, m: s.how == 'at line'))
    show('after F only', ev(filt=lambda s, m: s.how == 'after F'))
    show('hours 04-11 only', ev(setkw=dict(skip=((0, 3), (12, 23)))))
    show('skip 12-15 and 0-3', ev(setkw=dict(skip=((0, 3), (12, 15)))))
    for lo, hi in ((32, 68), (30, 70), (38, 62)): show(f'swings {lo}/{hi}', ev(setkw=dict(lo=lo, hi=hi)))
    for ac in (0, 3, 8, 12): show(f'C beyond A >= {ac}', ev(setkw=dict(ac_min=ac)))
    for tf in (3, 5): show(f'M{tf} chart', ev(setkw=dict(tf=tf)))
    show('re-entry 2 ($10 away)', ev(setkw=dict(reentry=2, away=10)))
    show('F RSI 35', ev(setkw=dict(flo=35)))
    show('F RSI 25', ev(setkw=dict(flo=25)))
