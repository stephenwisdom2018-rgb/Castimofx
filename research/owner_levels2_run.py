import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import research.apostle as A, research.owner_levels as O, research.owner_levels2 as V, pandas as pd
m1 = A.load().loc['2026-08-01':]
B = {5: O.bars(m1, 5), 15: O.bars(m1, 15)}; lines = O.make_lines(B[5])
sig = V.signals(B, lines, '2026-10-01', '2026-11-26')
pd.to_pickle(sig, '/tmp/claude-0/-home-user-Castimofx/bb4daf09-92ef-5dc5-8860-591d9d13dcd4/scratchpad/v2sig.pkl'); print(len(sig))
