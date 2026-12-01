"""Owner (1 Dec 2026): MIX of all the A-F ideas, each engine runs on its own (one trade at a time INSIDE an engine,
engines may overlap), 0.01 each, $0.10 cost. Combined min balance = peak closed equity minus (closed equity + the worst
point of every trade open at that time) (conservative).
  main  : buy at the B line (at-line limit) + CHOCH after F, stop $30, trail $10 after +$20, pause after 3 losses a day
  failC : the shape failed -> sell on the break of C, stop $30, trail
  acB   : pullback reached A -> buy the break back above B, stop $3 under the zone low (cancel at C)
  acE   : pullback reached A -> buy the break above E, stop $30
  rebuy : stop under F (<= $8) + 1 re-buy at the line (owner_af_rebuy)"""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_af_ideas as I, research.owner_af_more as M, research.owner_af_run as R, research.owner_af_rebuy as RB
import research.owner_af_failsell as FS, research.owner_af_acbreak as AB

def pause(t, k=3):
    keep = []; run = 0; until = pd.Timestamp(0)
    for r in t.itertuples():
        if r.t < until: continue
        keep.append(r.Index); run = run + 1 if r.pnl < 0 else 0
        if run >= k: until = r.out.normalize() + pd.Timedelta(days=1); run = 0
    return t.loc[keep]

def engines(m, a, b, mx=None, bx=None):
    """mx / bx: exit for main / acB (default trail 10 after +20). May version: trail 15 after +15 for both."""
    st = M.setups(m, a, b, **RB.K); X = dict(sl=30, trail=10, arm=20); MX = mx or X; BX = bx or X
    main = pd.concat([st[st.how == 'at line'].assign(stop=np.nan), I.choch_all(m, a, b, **RB.K)])     # no look-ahead (1 Dec)
    return {'main': pause(R.sim(m, main, **MX)),
            'failC': R.sim(m, FS.entries(m, a, b, at='C', stop='30'), **X),
            'acB': R.sim(m, AB.entries(m, a, b, kind='B', stop='low', cancel_c=True), **BX),
            'acE': R.sim(m, AB.entries(m, a, b, kind='E', stop='30', cancel_c=True), **X),
            'rebuy': RB.run(m, st, tries=1, fmax=8)}

def combo(ts):
    t = pd.concat(ts, ignore_index=True).sort_values('out'); ev = []
    closed = t.set_index('out').pnl.cumsum()
    peak = 0.0; dd = 0.0; tt = pd.concat(ts, ignore_index=True)
    for r in tt.sort_values('t').itertuples():
        c0 = closed[closed.index <= r.t].iloc[-1] if (closed.index <= r.t).any() else 0.0
        peak = max(peak, c0)
        openw = tt[(tt.t <= r.t) & (tt.out > r.t)].worst.sum()
        dd = max(dd, peak - (c0 + openw))
    return dict(trades=len(tt), win=round(100 * (tt.pnl > 0).mean()), net=round(tt.pnl.sum()), min_bal=round(dd))

if __name__ == '__main__':
    for f, a, b in (('data/XAUUSDb_M1_2025-12_2026-11.csv', '2026-01-05', '2026-11-26'), ('data/XAUUSDb_M1_2025-01_2025-08.csv', '2025-01-07', '2025-08-01')):
        m = I.load(f); E = engines(m, a, b)
        for k, t in E.items(): print(a[:4], f'{k:6s}', R.stats(t))
        for keys in (['main'], ['main', 'failC'], ['main', 'failC', 'acB'], ['main', 'failC', 'acE'], ['main', 'failC', 'acB', 'acE'],
                     ['main', 'failC', 'acB', 'acE', 'rebuy']):
            print(a[:4], '+'.join(keys), combo([E[k] for k in keys]))
