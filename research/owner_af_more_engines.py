"""Owner (1 Dec 2026): reach +$4,000 in 2026 at 0.01 with REAL new trades. Extra engines = the same main A-F logic on
other swing settings / options; their trades are dropped when they copy a trade already in the mix (same direction,
entry within 10 minutes). Judged on 2026 and 2025 Jan-Jul."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_af_mix as X, research.owner_af_ideas as I, research.owner_af_more as M, research.owner_af_run as R

T = dict(sl=30, trail=15, arm=15)

def main_engine(m, a, b, **kw):
    k = dict(lo=35, hi=65, skip=((12, 15),), ac_min=3, reentry=2, away=10); k.update(kw)
    st = M.setups(m, a, b, **k)
    s = st.assign(stop=np.nan)          # owner's rule (2 Dec): at line, or F then back up to B (beats CHoCH after the fix)
    return X.pause(R.sim(m, s, **T))

def add_new(base, extra, mins=10):
    if not len(extra): return extra
    keep = []
    for r in extra.itertuples():
        near = base[(abs((base.t - r.t).dt.total_seconds()) <= mins * 60)]
        if not len(near): keep.append(r.Index)
    return extra.loc[keep]

if __name__ == '__main__':
    for f, a, b in (('data/XAUUSDb_M1_2025-12_2026-11.csv', '2026-01-05', '2026-11-26'), ('data/XAUUSDb_M1_2025-01_2025-08.csv', '2025-01-07', '2025-08-01')):
        m = I.load(f); E = X.engines(m, a, b, mx=T, bx=T); base = [E[k] for k in ('main', 'failC', 'acB', 'acE')]
        allb = pd.concat(base); print(a[:4], 'mix now', X.combo(base))
        for name, kw in (('swings 32/68', dict(lo=32, hi=68)), ('swings 38/62', dict(lo=38, hi=62)), ('swings 30/70', dict(lo=30, hi=70)),
                         ('C beyond A >= 0', dict(ac_min=0)), ('hours 12-15 too', dict(skip=())), ('M2 chart', dict(tf=2)), ('M3 chart', dict(tf=3))):
            ex = add_new(allb, main_engine(m, a, b, **kw))
            print(a[:4], f'  + {name:16s} new trades {len(ex):3d} net {round(ex.pnl.sum()) if len(ex) else 0:+5d} ->', X.combo(base + [ex]))

def big_mix(m, a, b):
    """the +$4,000 mix (1 Dec 2026): 4-part May version + main on 38/62, M2, C>=0, 32/68 + fail-sell on 38/62 and 32/68
    (each extra keeps only trades that do not copy one already in the mix)."""
    import research.owner_af_failsell as FS
    E = X.engines(m, a, b, mx=T, bx=T); ts = [E[k].assign(part=k) for k in ('main', 'failC', 'acB', 'acE')]
    for name, kw in (('main 38/62', dict(lo=38, hi=62)), ('main M2', dict(tf=2)), ('main C>=0', dict(ac_min=0)), ('main 32/68', dict(lo=32, hi=68))):
        ts.append(add_new(pd.concat(ts), main_engine(m, a, b, **kw)).assign(part=name))
    for lo, hi in ((38, 62), (32, 68)):
        t = R.sim(m, FS.entries(m, a, b, at='C', stop='30', lo=lo, hi=hi), sl=30, trail=10, arm=20)
        ts.append(add_new(pd.concat(ts), t).assign(part=f'failC {lo}/{hi}'))
    return ts
