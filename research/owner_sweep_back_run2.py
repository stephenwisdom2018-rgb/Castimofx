import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import numpy as np, pandas as pd
import research.apostle as A, research.owner_sweep_back as SB
m1 = A.load()
st = SB.setups(m1, '2026-01-05', '2026-11-26', key='start', ma='any')
df = pd.DataFrame(st); df.to_csv('research/owner_sweep_back_start.csv', index=False)
print('setups', len(st), 'buys', (df.d == 1).sum(), 'sells', (df.d == -1).sum())
print(df[(df.entry_t >= '2026-10-22') & (df.entry_t < '2026-10-23')].to_string())
for X in (10, 20, 30):
    res = [SB.first_hit(m1, s['entry_t'], s['entry'], s['d'], X) for s in st]; res = [x for x in res if x is not None]
    print(f'+{X} before -{X}: {round(100*np.mean(res))}% ({len(res)})')
df['m'] = pd.to_datetime(df.entry_t).dt.month; print(df.groupby('m').size().to_dict())
