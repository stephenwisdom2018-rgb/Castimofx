import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import numpy as np, pandas as pd
import research.apostle as A, research.owner_levels as O, research.owner_sweep_back as SB
m1 = A.load()
b = O.bars(m1, 5).loc['2026-01-05':'2026-11-25']; rng = np.random.default_rng(1)
for key in ('low', 'entry'):
    st = SB.setups(m1, '2026-01-05', '2026-11-26', key=key)
    pd.DataFrame(st).to_csv(f'research/owner_sweep_back_{key}.csv', index=False)
    print(key, 'setups', len(st), 'buys', sum(s['d'] == 1 for s in st), 'sells', sum(s['d'] == -1 for s in st))
    for X in (10, 20, 30):
        res = [SB.first_hit(m1, s['entry_t'], s['entry'], s['d'], X) for s in st]; res = [x for x in res if x is not None]
        print(f'  +{X} before -{X}: {round(100*np.mean(res))}%  ({len(res)})')
g = b[b.c > b.o].sample(600, random_state=1); rd = b[b.c < b.o].sample(600, random_state=2)
for X in (10, 20, 30):
    res = [SB.first_hit(m1, t + pd.Timedelta(minutes=5), r.c, 1, X) for t, r in g.iterrows()] + \
          [SB.first_hit(m1, t + pd.Timedelta(minutes=5), r.c, -1, X) for t, r in rd.iterrows()]
    res = [x for x in res if x is not None]; print(f'baseline +{X} before -{X}: {round(100*np.mean(res))}%')
