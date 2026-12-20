"""Owner 20 Dec 2026: $10K challenge, FULL MIX at 0.02, ONE month day by day (closed P&L per day).
Pass = +$800, fail = day <= -$400 or balance <= $9,000. Arg: month, e.g. 2026-03. Env LOT=1 (0.01) and FUNDED=1 (no +8% target) for the funded account.
Run: CASTIMO_FILES=data/XAUUSDb_M1_2025-12_2026-11.csv CASTIMO_FILL=market CASTIMO_SKIP_HOURS=8-13 python research/prop10k_month.py 2026-03"""
import sys, os
M = sys.argv[1] if len(sys.argv) > 1 else '2026-03'
os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import pandas as pd
import research.all_engines as A, research.day_stop as DS
import research.owner_af_buyE as B, research.owner_af_run as OR, research.owner_af_ideas as I
base, L, G3, CH = A.engines()
m = I.load(os.environ['CASTIMO_FILES']); st = B.entries_piv(m, DS.S, DS.E, tf=5, piv=3)
r = OR.sim(m, st, sl=30, tp=999, trail=40, arm=40)
X = [q[:3] for q in base + L + G3 + CH] + [(pd.Timestamp(a), pd.Timestamp(b), float(p)) for a, b, p in zip(r.t, r.out, r.pnl)]
LOT = float(os.environ.get('LOT', '2')); FUNDED = os.environ.get('FUNDED') == '1'   # funded: no +8% target
PAUSE = float(os.environ['PAUSE']) if os.environ.get('PAUSE') else None   # owner: no NEW trades once the day's closed loss <= -PAUSE
if PAUSE:
    X.sort(key=lambda q: q[0]); kept = []; skipped = 0
    for q in X:
        day = q[0].normalize()
        lost = sum(LOT * k[2] for k in kept if k[1].normalize() == day and k[1] <= q[0])
        if lost <= -PAUSE: skipped += 1; continue
        kept.append(q)
    print('paused trades skipped', skipped); X = kept
s = pd.Series([LOT * q[2] for q in X], index=[pd.Timestamp(q[1]) for q in X]).sort_index()
d = s.groupby(s.index.normalize()).agg(['sum', 'size']).reindex(DS.DAYS, fill_value=0)
d = d[d.index.strftime('%Y-%m') == M]
bal = 10000.0; low = bal; status = 'running'
for day, row in d.iterrows():
    bal += row['sum']; low = min(low, bal); note = ''
    if status == 'running':
        if row['sum'] <= -400: status = note = 'FAIL (day -4%)'
        elif bal <= 9000: status = note = 'FAIL (max -10%)'
        elif not FUNDED and bal >= 10800: status = note = 'PASS'
    print(f"{day:%a %d %b}  trades {int(row['size']):3d}  day ${row['sum']:7.0f}  balance ${bal:7.0f}  {note}")
print(f'end ${bal:.0f} | lowest ${low:.0f} | result {status}')
