"""Owner 24 Dec: 'close all trades at midnight -> you know the real things' (floating can't hide).
Rebuilds the corrected MIX 2026 list WITH direction + entry, then closes every trade still open at the last M1 bar of
its entry day (server time), no reopen. Writes research/mix_mid_2026.csv (eng,t,out,pnl,pnl_mid,out_mid).
CASTIMO_END=2026-12-24 CASTIMO_FILES=data/XAUUSDb_M1_2025-12_2026-12.csv CASTIMO_FILL=market CASTIMO_SKIP_HOURS=8-13 python research/mix_list_mid.py 2026"""
import sys, os
os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); YR = os.environ.get('YR', '2026'); sys.argv = ['x', YR]
import numpy as np, pandas as pd
import research.all_engines as A, research.owner_af_buyE as B, research.owner_af_run as OR, research.owner_af_ideas as I
import research.day_stop as DS, research.micro3_reentry as MR, research.more_opps as O, research.m5_chain as C
base0, L0, G30, CH0 = A.engines()
info = {}
main_ids = {id(x) for x in MR.MAIN}
for x in MR.MAIN + MR.EAZ + O.MZd + MR.DB: info[(pd.Timestamp(x[0]), pd.Timestamp(x[6]))] = (x[3], x[4], 30.0 if id(x) in main_ids else abs(x[5] - x[4]) / 2, x[5])
for t, ex, d, e, rk, tg in MR.INFO + C.INFO: info.setdefault((pd.Timestamp(t), pd.Timestamp(ex)), (d, e, rk, tg))
m = I.load(os.environ['CASTIMO_FILES']); st = B.entries_piv(m, DS.S, DS.E, tf=5, piv=3)
r5 = OR.sim(m, st, sl=30, tp=999, trail=40, arm=40); s5 = st.drop_duplicates('t').set_index('t')
rows = []
for name, L in (('main', base0), ('g3', G30), ('chain', CH0)):
    for q in L: rows.append(dict(eng=name, t=q[0], out=q[1], pnl=q[2], de=info.get((pd.Timestamp(q[0]), pd.Timestamp(q[1])))))
for r in r5.itertuples(): rows.append(dict(eng='m5', t=r.t, out=r.out, pnl=r.pnl, de=(s5.loc[r.t, 'd'], s5.loc[r.t, 'e'], abs(s5.loc[r.t, 'e'] - s5.loc[r.t, 'stop']), np.nan)))
T = pd.DataFrame(rows); print('trades', len(T), 'missing entry info', T.de.isna().sum(), round(T[T.de.isna()].pnl.sum()))
mt, c, sp = m.index, m.c.to_numpy(), m.sp.to_numpy()
pm, om = [], []
for r in T.itertuples():
    k = mt.searchsorted(r.t.normalize() + pd.Timedelta(days=1)) - 1          # last bar of the entry day
    if r.out <= mt[k] or r.de is None: pm.append(r.pnl); om.append(r.out); continue
    d, e = r.de[:2]; px = c[k] if d == 1 else c[k] + sp[k]
    pm.append(d * (px - e) - (0.1 if r.eng != 'main' else 0)); om.append(mt[k])
T['pnl_mid'] = pm; T['out_mid'] = om; T['d'] = [x[0] if x else np.nan for x in T.de]; T['e'] = [x[1] if x else np.nan for x in T.de]; T['risk'] = [x[2] if x else np.nan for x in T.de]; T['tgt'] = [x[3] if x else np.nan for x in T.de]
T.drop(columns='de').to_csv(f'research/mix_mid_{YR}.csv', index=False)
print('crossing midnight', (T.out_mid != T.out).sum(), '| normal', round(T.pnl.sum()), '| midnight close', round(T.pnl_mid.sum()))
