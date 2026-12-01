"""Owner (1 Dec 2026): look at WON vs LOST A-F setups (owner_abcdef_2026.csv) and find the conditions that separate them.
Outcome = +$20 before -$20 from the B-line entry (M1). Features at the entry. Find conditions on Jan-Jun, check on Jul-Nov."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import numpy as np, pandas as pd
import research.apostle as A, research.owner_abcdef as F, research.owner_levels as O, research.wonder as W
m1 = A.load(); st = pd.read_csv('research/owner_abcdef_2026.csv', parse_dates=['A', 'B', 'C', 'E', 'entry_t'])
b = O.bars(m1, 1); h, l, c = b.h, b.l, b.c
h1 = m1.c.resample('60min').last().dropna(); ema50 = h1.ewm(span=50).mean()
m15 = m1.resample('15min').agg(dict(h='max', l='min', c='last')).dropna(); atr = (m15.h - m15.l).rolling(14).mean()
rows = []
for r in st.itertuples():
    d = r.d; pA, pB, pC, pE = (l.loc[r.A] if d == 1 else h.loc[r.A]), (h.loc[r.B] if d == 1 else l.loc[r.B]), \
                             (l.loc[r.C] if d == 1 else h.loc[r.C]), (h.loc[r.E] if d == 1 else l.loc[r.E])
    hh = h1.loc[:r.entry_t].iloc[-2]; ee = ema50.loc[:r.entry_t].iloc[-2]
    rows.append(dict(t=r.entry_t, d=d, how=r.how, hour=r.entry_t.hour, dow=r.entry_t.dayofweek,
                     EB=abs(pE - pB), BC=abs(pB - pC), AC=abs(pA - pC), wait=(r.entry_t - r.E).total_seconds() / 60,
                     CE_min=(r.E - r.C).total_seconds() / 60, h1_with=int((hh - ee) * d > 0),
                     atr=atr.loc[:r.entry_t].iloc[-1],
                     win20=F.first_hit(m1, r.entry_t, r.line, d, 20), win10=F.first_hit(m1, r.entry_t, r.line, d, 10)))
df = pd.DataFrame(rows).dropna(subset=['win20']); df['win20'] = df.win20.astype(int)
df.to_csv('research/owner_af_features.csv', index=False)
if __name__ == '__main__':
    print('all', len(df), round(100 * df.win20.mean()))
    for f in ('EB', 'BC', 'AC', 'wait', 'CE_min', 'atr'):
        q = pd.qcut(df[f], 3, labels=['low', 'mid', 'high'], duplicates='drop')
        print(f, {k: (len(g), round(100 * g.win20.mean())) for k, g in df.groupby(q, observed=True)})
    for f in ('h1_with', 'how', 'd', 'dow'):
        print(f, {k: (len(g), round(100 * g.win20.mean())) for k, g in df.groupby(f)})
    hb = pd.cut(df.hour, [0, 4, 8, 12, 16, 20, 24], right=False)
    print('hour', {str(k): (len(g), round(100 * g.win20.mean())) for k, g in df.groupby(hb, observed=True)})
