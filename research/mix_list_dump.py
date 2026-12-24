"""Dump the corrected MIX 2026 trade list (normal stops, as EA v1.32: main engines + M5 structure) for ladder tests.
CASTIMO_FILES=data/XAUUSDb_M1_2025-12_2026-11.csv CASTIMO_FILL=market CASTIMO_SKIP_HOURS=8-13 python research/mix_list_dump.py 2026"""
import sys, os
os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
Y = sys.argv[1] if len(sys.argv) > 1 else '2026'; sys.argv = ['x', Y]
import pandas as pd
import research.all_engines as A, research.owner_af_buyE as B, research.owner_af_run as OR, research.owner_af_ideas as I
import research.day_stop as DS
FILE = os.environ['CASTIMO_FILES']
S, E = DS.S, DS.E
base0, L0, G30, CH0 = A.engines()
print('sample', base0[0], L0[0] if L0 else None, G30[0] if G30 else None, CH0[0] if CH0 else None)
m = I.load(FILE); st = B.entries_piv(m, S, E, tf=5, piv=3); r5 = OR.sim(m, st, sl=30, tp=999, trail=40, arm=40)
print(r5.head(2)); print(r5.columns.tolist())
rows = []
for name, L in (('main', base0), ('legs', L0), ('g3', G30), ('chain', CH0)):
    for q in L: rows.append(dict(eng=name, t=q[0], x=q[1], pnl=q[2]))
pd.DataFrame(rows).to_csv(f'research/mix_list_{Y}{os.environ.get("SUF", "")}_main.csv', index=False); r5.to_csv(f'research/mix_list_{Y}{os.environ.get("SUF", "")}_m5.csv', index=False)
print('main', sum(r['pnl'] for r in rows), 'm5', r5.pnl.sum())
