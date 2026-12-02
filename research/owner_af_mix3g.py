"""Owner (2 Dec 2026): the full mix with the NEW main rule (3 green candles above the MA10 at line B first, then buy,
stop $30, trail $15 after +$15). Same other parts: fail-sells, A-C break B/E, order block M5, FVG M15, pyramid at +$15
(real fills), per-part losing hours, skip 08/18, extra parts only with new trades."""
import sys, os, functools; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_af_run as R, research.owner_af_mix as X, research.owner_af_more_engines as Q, research.owner_smc as SMC
import research.owner_af_3green as G, research.owner_af_failsell as FS
BAD = {'acB': [8], 'acE': [4], 'failC': [2, 9, 20, 23], 'failC 38/62': [5, 17, 19], 'fvg M15': [5, 6], 'main': [8, 17, 18],
       'main 32/68': [2, 17], 'main 38/62': [1, 4, 18], 'main C>=0': [4, 17], 'ob M5': [11, 17, 18]}
T = dict(sl=30, trail=15, arm=15)

def main3g(m, a, b, **kw):
    k = dict(lo=35, hi=65, ac_min=3.0, tol=2.0, need_rsi=True, cap=1e9); k.update(kw)
    return X.pause(R.sim(m, G.entries(m, a, b, **k).assign(stop=np.nan), **T))

def mix(m, a, b, new_main=True, pyr=True, new_extras=None, hours=True):
    new_extras = new_main if new_extras is None else new_extras
    orig = R.sim
    if pyr: R.sim = functools.partial(orig, add_at=15, add_slip=0.3)
    try:
        E = X.engines(m, a, b, mx=T, bx=T)
        ts = [(main3g(m, a, b) if new_main else E['main']).assign(part='main')] + [E[k].assign(part=k) for k in ('failC', 'acB', 'acE')]
        for name, kw in (('main 38/62', dict(lo=38, hi=62)), ('main C>=0', dict(ac_min=0)), ('main 32/68', dict(lo=32, hi=68))):
            x = main3g(m, a, b, **kw) if new_extras else Q.main_engine(m, a, b, **kw)
            ts.append(Q.add_new(pd.concat(ts), x).assign(part=name))
        for lo, hi in ((38, 62), (32, 68)):
            ts.append(Q.add_new(pd.concat(ts), R.sim(m, FS.entries(m, a, b, at='C', stop='30', lo=lo, hi=hi), sl=30, trail=10, arm=20)).assign(part=f'failC {lo}/{hi}'))
        for kind, tf in (('ob', 5), ('fvg', 15)):
            ts.append(Q.add_new(pd.concat(ts), R.sim(m, SMC.signals(m, a, b, kind=kind, tf=tf), sl=30, trail=15, arm=15)).assign(part=f'{kind} M{tf}'))
    finally:
        R.sim = orig
    t = pd.concat(ts, ignore_index=True)
    if not hours: return t.reset_index(drop=True)          # no hour cuts at all (walk-forward test)
    return t[[not (r.t.hour in BAD.get(r.part, []) or r.t.hour in (8, 18)) for r in t.itertuples()]].reset_index(drop=True)

def mix_gf(m, a, b, pyr=True, sweep=True, cap=20.0, tries=2, hours=3):
    """2 Dec: the full mix with the owner's 3G-F main (3 greens at B after RSI, stop under the lowest low capped $cap,
    max `tries` per shape, only `hours` after E) instead of the old main."""
    import research.owner_af_3green2 as G2
    c = G2.candidates(m, a, b, cancel_c=False); dist = (c.e - c.stop).abs(); c['stop'] = np.where(dist > cap, c.e - c.d * cap, c.stop)
    gf = G2.run(m, c, tries=tries, hours=hours).assign(part='main 3G-F')
    orig = R.sim
    if pyr: R.sim = functools.partial(orig, add_at=15, add_slip=0.3)
    try:
        E = X.engines(m, a, b, mx=T, bx=T)
        ts = [gf] + [E[k].assign(part=k) for k in ('failC', 'acB', 'acE')]
        for name, kw in (('main 38/62', dict(lo=38, hi=62)), ('main C>=0', dict(ac_min=0)), ('main 32/68', dict(lo=32, hi=68))):
            ts.append(Q.add_new(pd.concat(ts), Q.main_engine(m, a, b, **kw)).assign(part=name))
        for lo, hi in ((38, 62), (32, 68)):
            ts.append(Q.add_new(pd.concat(ts), R.sim(m, FS.entries(m, a, b, at='C', stop='30', lo=lo, hi=hi), sl=30, trail=10, arm=20)).assign(part=f'failC {lo}/{hi}'))
        kinds = (('ob', 5), ('fvg', 15)) + ((('sweep', 5),) if sweep else ())
        for kind, tf in kinds:
            ts.append(Q.add_new(pd.concat(ts), R.sim(m, SMC.signals(m, a, b, kind=kind, tf=tf), sl=30, trail=15, arm=15)).assign(part=f'{kind} M{tf}'))
    finally:
        R.sim = orig
    t = pd.concat(ts, ignore_index=True)
    return t[[not (r.t.hour in BAD.get(r.part, []) or r.t.hour in (8, 18)) for r in t.itertuples()]].reset_index(drop=True)
