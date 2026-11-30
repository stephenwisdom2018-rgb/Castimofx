import sys, os, glob; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
sys.argv = ['x', '2026']
import research.apostle as A, pandas as pd, numpy as np
m1 = A.load(); mh, ml, ms, mt = m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.index
SP = '/tmp/claude-0/-home-user-Castimofx/bb4daf09-92ef-5dc5-8860-591d9d13dcd4/scratchpad'
sigs = []
for f in sorted(glob.glob(SP + '/s5_*.pkl')): sigs += pd.read_pickle(f)
nov = pd.read_csv('research/owner_nov_signals_v5.csv', parse_dates=['time'])
sigs += [dict(time=r.time, side=r.side, d=1 if r.side == 'BUY' else -1, entry=r.entry, tf=r.tf, line=r.line) for r in nov.itertuples()]
sigs.sort(key=lambda x: x['time'])
pd.DataFrame(sigs).drop(columns=[c for c in ('line_made', 'first') if c in pd.DataFrame(sigs).columns]).to_csv('research/owner_2026_signals_run5.csv', index=False)
def run(SL, TP):
    busy = pd.Timestamp(0); rows = []
    for s in sigs:
        if s['time'] < busy: continue
        d = s['d']; j = mt.searchsorted(s['time']); e = s['entry'] + (ms[j] if d == 1 else 0); sl, tp = e - d * SL, e + d * TP
        hs = (ml[j:] <= sl) if d == 1 else (mh[j:] + ms[j:] >= sl); ht = (mh[j:] >= tp) if d == 1 else (ml[j:] + ms[j:] <= tp)
        a = int(np.argmax(hs)) if hs.any() else 10**9; b = int(np.argmax(ht)) if ht.any() else 10**9
        if a == b == 10**9: break
        rows.append((s['time'], TP - 0.1 if b < a else -SL - 0.1)); busy = mt[j + min(a, b)]
    t = pd.DataFrame(rows, columns=['time', 'pnl']).set_index('time'); return t
for SL, TP in ((10, 20), (10, 30), (10, 40), (10, 60)):
    t = run(SL, TP); eq = t.pnl.cumsum().to_numpy(); dd = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
    m = t.pnl.resample('ME').agg(['sum', 'count', lambda x: (x > 0).sum()])
    print(f'SL {SL} TP {TP}: trades {len(t)} win% {round(100*(t.pnl>0).mean())} net {round(t.pnl.sum())} drop {round(dd)}')
    print('  months', [(i.strftime('%b'), int(r['sum']), int(r['count']), int(r.iloc[2])) for i, r in m.iterrows()])
