"""Owner (1 Dec 2026): a TINY version for a $200 account (max drop 40% = $80 at 0.01). All A-F/SMC parts re-run with a
small stop (every stop capped at $cap), trail $tr after +$arm, no pyramid; then one trade at a time + per-part losing
hours; search the part sets whose biggest drop stays <= $80 in 2026 AND 2025."""
import sys, os, itertools, functools; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_af_run as R, research.owner_af_ideas as I, research.owner_af_more_engines as Q, research.owner_smc as SMC
import research.owner_small_account as S
orig = R.sim
BAD = {'acB': [8], 'acE': [4], 'failC': [2, 9, 20, 23], 'failC 38/62': [5, 17, 19], 'fvg M15': [5, 6], 'main': [8, 17, 18],
       'main 32/68': [2, 17], 'main 38/62': [1, 4, 18], 'main C>=0': [4, 17], 'ob M5': [11, 17, 18]}

def capped(cap, tr, arm):
    def w(m1, st, **kw):
        st = st.copy()
        if 'stop' in st.columns:
            dist = (st.e - st.stop).abs(); st['stop'] = np.where(dist > cap, st.e - st.d * cap, st.stop)
        kw['sl'] = cap; kw['trail'] = tr; kw['arm'] = arm; kw.pop('add_at', None); kw.pop('tp', None)
        return orig(m1, st, **kw)
    return w

def build(m, a, b, cap, tr, arm):
    R.sim = capped(cap, tr, arm)
    try:
        ts = Q.big_mix(m, a, b)
        for kind, tf in (('ob', 5), ('fvg', 15)):
            ts.append(Q.add_new(pd.concat(ts), R.sim(m, SMC.signals(m, a, b, kind=kind, tf=tf), sl=cap)).assign(part=f'{kind} M{tf}'))
    finally:
        R.sim = orig
    t = pd.concat(ts, ignore_index=True); t = t[t.part != 'main M2']
    return t[[not (r.t.hour in BAD.get(r.part, []) or r.t.hour in (8, 18)) for r in t.itertuples()]].reset_index(drop=True)
