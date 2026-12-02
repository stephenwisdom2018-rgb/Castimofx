"""Owner (2 Dec 2026): honest WALK-FORWARD test of cutting bad hours. Each month of 2026 is traded with cuts chosen ONLY
from data before that month (2025 Jan-Jul + the earlier 2026 months). Trade lists: chosen mix with NO hour cuts
(owner_af_mix3g.mix(hours=False) + sweep M5)."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import pandas as pd, numpy as np
import research.owner_small_account as S
P = S.P

def run(t26, t25, key='parthour', thr=-30.0, nmin=3, use25=True):
    out = []
    for mo in range(1, 12):
        s = pd.Timestamp(f'2026-{mo:02d}-01'); e = s + pd.offsets.MonthBegin(1)
        hist = pd.concat(([t25] if use25 else []) + [t26[t26.out < s]])
        cur = t26[(t26.t >= s) & (t26.t < e)]
        if key == 'none': out.append(cur); continue
        kf = (lambda x: list(zip(x.part, x.t.dt.hour))) if key == 'parthour' else (lambda x: list(x.t.dt.hour))
        g = hist.assign(k=kf(hist)).groupby('k').pnl.agg(['sum', 'count'])
        bad = set(g[(g['sum'] < thr) & (g['count'] >= nmin)].index)
        out.append(cur[[k not in bad for k in kf(cur)]])
    return pd.concat(out)

if __name__ == '__main__':
    t26 = pd.read_pickle(P + 'wf_raw_2026.pkl'); t25 = pd.read_pickle(P + 'wf_raw_2025.pkl')
    for name, kw in (('no cuts', dict(key='none')), ('walk-forward hour (all parts)', dict(key='hour')),
                     ('walk-forward part+hour, < -$30', dict(key='parthour', thr=-30)), ('walk-forward part+hour, < $0', dict(key='parthour', thr=0)),
                     ('walk-forward part+hour, < -$60', dict(key='parthour', thr=-60))):
        x = run(t26, t25, **kw); r = S.report(x)
        print(f'{name:32s}', r, 'trades', len(x), x.set_index('t').pnl.resample('ME').sum().round().astype(int).tolist(), flush=True)
