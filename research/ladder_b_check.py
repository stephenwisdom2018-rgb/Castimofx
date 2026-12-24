"""Ladder B (EA v1.32 REAL) from a small start, on the corrected 2026 MIX list (research/mix_list_dump.py).
Engines by CLOSED balance at entry: M5 structure + legs always; + M5 3-green + chain from $250; + main (Robust+) from $300.
Lot plan: 0.01 < $500, 0.02 to $1,499, then 0.01 per $500. Blown = closed balance <= 0.
python research/ladder_b_check.py START_BALANCE"""
import sys
import numpy as np, pandas as pd
import os; SUF = os.environ.get('SUF', '')
CAP = int(os.environ.get('CAP', 999))
S0 = float(sys.argv[1]) if len(sys.argv) > 1 else 200
a = pd.read_csv(f'research/mix_list_2026{SUF}_main.csv', parse_dates=['t', 'x']).rename(columns={'x': 'out'})
b = pd.read_csv(f'research/mix_list_2026{SUF}_m5.csv', parse_dates=['t', 'out']); b['eng'] = 'm5'
T = pd.concat([a[['eng', 't', 'out', 'pnl']], b[['eng', 't', 'out', 'pnl']]]).sort_values('t').reset_index(drop=True)
if os.environ.get('MID') == '1':
    M = pd.read_csv('research/mix_mid_2026.csv', parse_dates=['t', 'out', 'out_mid'])
    T = M.assign(out=M.out_mid, pnl=M.pnl_mid)[['eng', 't', 'out', 'pnl']].sort_values('t').reset_index(drop=True)
if os.environ.get('NOLEGS') == '1': T = T[T.eng != 'legs'].reset_index(drop=True)
NEED = {'m5': 0, 'legs': 0, 'g3': 250, 'chain': 250, 'main': 300}
def lot(bal): return 1 if bal < 500 else (2 if bal < 1500 else int(bal // 500))
tt, oo, pp, ee = T.t.to_numpy(), T.out.to_numpy(), T.pnl.to_numpy(), T.eng.to_numpy()
def run(t0, t1=None):
    bal = S0; low = S0; pend = []          # (out time, pnl*lot)
    i = np.searchsorted(tt, np.datetime64(t0))
    jend = len(tt) if t1 is None else np.searchsorted(tt, np.datetime64(t1))
    for j in range(i, jend):
        while pend and pend[0][0] <= tt[j]:
            bal += pend.pop(0)[1]; low = min(low, bal)
            if bal <= 0: return 0, low, True
        if bal >= NEED[ee[j]] and sum(1 for q in pend if q[0] > tt[j]) < CAP:
            pend.append((oo[j], pp[j] * lot(bal))); pend.sort(key=lambda q: q[0])
    for q in pend:
        if t1 is not None and q[0] > np.datetime64(t1): continue
        bal += q[1]; low = min(low, bal)
        if bal <= 0: return 0, low, True
    return bal, low, False
print(f'START ${S0:.0f}')
for m in pd.date_range('2026-01-01', os.environ.get('LAST', '2026-11-01'), freq='MS'):
    end, low, bl = run(m, m + pd.offsets.MonthBegin(1))
    print(f"{m:%b}: month end ${end:,.0f} lowest ${low:,.0f} {'BLOWN' if bl else ''}")
days = sorted(set(pd.to_datetime(tt).normalize()))
R = [run(d) for d in days]
print(f"any-day starts {len(days)}: blown {sum(r[2] for r in R)} | lowest under $50: {sum(r[1] < 50 for r in R)} | median end ${np.median([r[0] for r in R]):,.0f}")
