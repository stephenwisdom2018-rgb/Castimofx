"""Owner count setups: zone lifetime x 'next trade below the last winning trade' rule, Oct-Dec 2026, stop $20 / TP $30,
0.01. M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_count_life.py"""
import sys
sys.path.insert(0, '.'); sys.path.insert(0, 'research')
import numpy as np, pandas as pd
import owner_count as oc, owner_count_sltp as R
oc.KEEP = True
M = ('2026-10', '2026-11', '2026-12')
df = oc.load(); ix = df.index; rows = []
for life, lab in ((None, 'forever'), (1440, '1 day'), (2880, '2 days'), (4320, '3 days'), (7200, '5 days'), ('opp', 'until other side')):
    for rule in (False, True):
        oc.MAXAGE = None if life in (None, 'opp') else life; oc.OPPEND = life == 'opp'
        oc.OUTCOME = (lambda s: (lambda r: (r[1], r[2] > 0))(R.run(df, [s], 20, 30)[0])) if rule else None
        S = oc.find(df, M)[0]; T = R.run(df, S, 20, 30)
        r = dict(zone=lab, below_last_win='yes' if rule else 'no')
        for m in M:
            Tm = [x for x in T if ix[x[0]].strftime('%Y-%m') == m]
            r[m[5:]] = round(sum(x[2] for x in Tm)); r['n' + m[5:]] = len(Tm)
        r['total'] = r['10'] + r['11'] + r['12']; r['win%'] = round(100 * np.mean([x[2] > 0 for x in T])) if T else 0
        r['dd'] = round(max(R.min_balance(df, [x for x in T if ix[x[0]].strftime('%Y-%m') == m]) for m in M))
        rows.append(r); print(r, flush=True)
print(pd.DataFrame(rows).sort_values('total', ascending=False).to_string(index=False))
