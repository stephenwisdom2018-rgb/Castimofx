import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import numpy as np, pandas as pd
import research.apostle as A, research.owner_sweep_back as SB
m1 = A.load()
for run, fin in ((20, None), (0, 70), (20, 70), (0, 68)):
    st = SB.setups(m1, '2026-01-05', '2026-11-26', key='start', ma='any', run=run, finish=fin)
    df = pd.DataFrame(st); df.to_csv(f'research/owner_sweep_back_r{run}_f{fin}.csv', index=False)
    hit = {X: [x for x in (SB.first_hit(m1, s['entry_t'], s['entry'], s['d'], X) for s in st) if x is not None] for X in (10, 20, 30)}
    print(f'run {run} rsi {fin}: setups {len(st)}', {X: round(100 * np.mean(v)) for X, v in hit.items()})
