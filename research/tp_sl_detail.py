"""Full monthly / weekly / daily report for the main TP/SL choices from tp_sl_grid.py. Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
import pandas as pd, research.tp_sl_grid as G
PICK = {'Now (2R)': {}, 'Target 5R': dict(tk=5), 'Trail 2R/1.5R trend': dict(tk=0, act=2, trail=1.5, cond='trend'),
        'Trail 2R/0.5R trend': dict(tk=0, act=2, trail=0.5, cond='trend')}
out = {}
for k, kw in PICK.items():
    r = G.run(**kw); out[k] = r
    print(G.Y, k, {a: b for a, b in r.items() if a != 'weeks'}, flush=True)
pd.to_pickle(out, f'research/tp_sl_detail_{G.Y}.pkl')
