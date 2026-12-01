import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import numpy as np, pandas as pd
import research.apostle as A, research.owner_abcdef as F
m1 = A.load()
st = F.setups(m1, '2026-01-05', '2026-11-26'); df = pd.DataFrame(st); df.to_csv('research/owner_abcdef_2026.csv', index=False)
print('setups', len(df), 'buys', (df.d == 1).sum(), 'sells', (df.d == -1).sum())
print(df.how.value_counts().to_dict()); print('per month', df.groupby(pd.to_datetime(df.entry_t).dt.month).size().to_dict())
rng = np.random.default_rng(1); mt = m1.loc['2026-01-05':'2026-11-25'].index
rt = mt[rng.integers(0, len(mt), 1500)]; rd = rng.choice([1, -1], 1500)
for X in (5, 10, 20):
    res = [F.first_hit(m1, s['entry_t'], s['line'], s['d'], X) for s in st]; res = [x for x in res if x is not None]
    base = [F.first_hit(m1, t, m1.c.loc[t], d, X) for t, d in zip(rt, rd)]; base = [x for x in base if x is not None]
    print(f'+{X} before -{X}: setups {round(100*np.mean(res))}%  chance {round(100*np.mean(base))}%')
