"""Owner's walk-through 23 Dec 2026: 15 Dec 20:00 -> buy 16 Dec ~20:45-20:51 (server). Draws the owner's points."""
import sys, os; sys.path.insert(0, '.'); sys.path.insert(0, 'research'); os.environ['M1_FILE'] = 'data/XAUUSDb_M1_2025-12_2026-12.csv'
import owner_ae15 as o, pandas as pd
df = o.load(); d = df['2026-12-15 19:30':'2026-12-16 21:30']; n = len(d); ix = d.index
P = [('A', '2026-12-15 20:02', 3726.59, 1), ('1', '2026-12-15 21:00', 3710.85, 0), ('B', '2026-12-15 22:00', 3723.39, 1),
     ('2', '2026-12-16 02:17', 3686.45, 0), ('C', '2026-12-16 02:44', 3704.24, 1), ('3', '2026-12-16 04:13', 3670.95, 0),
     ('D', '2026-12-16 05:08', 3694.57, 1), ('low', '2026-12-16 18:36', 3613.40, 0), ('high', '2026-12-16 19:45', 3629.94, 1),
     ('higher low 3615 (RSI 20)', '2026-12-16 20:07', 3614.89, 0)]
W, H, p = 1500, 640, 55; hi, lo = d.high.max() + 3, d.low.min() - 3
X = lambda t: p + ix.get_indexer([pd.Timestamp(t)], method='nearest')[0] * (W - 2 * p) / n
Y = lambda v: 40 + (hi - v) * (H - 80) / (hi - lo)
s = ['<rect width="100%" height="100%" fill="#fff"/><text x="55" y="24" font-size="17" font-weight="bold">Your walk-through: 15 Dec 20:00 to 16 Dec 21:30 (server), 1-minute</text>']
for i, (t, r) in enumerate(d.iterrows()):
    x = p + i * (W - 2 * p) / n
    s.append(f'<line x1="{x:.1f}" y1="{Y(r.high):.1f}" x2="{x:.1f}" y2="{Y(r.low):.1f}" stroke="#335"/>')
    if t.minute == 0 and t.hour % 2 == 0: s.append(f'<text x="{x:.1f}" y="{H-8}" font-size="12" fill="#666">{t:%d %H:%M}</text>')
for nm, t, v, top in P:
    col = '#c22' if top else '#22c'
    dx, dy = {'low': (-70, 22), 'higher low 3615 (RSI 20)': (-120, 40)}.get(nm, (-8, -10 if top else 20))
    s.append(f'<circle cx="{X(t):.1f}" cy="{Y(v):.1f}" r="4" fill="{col}"/><text x="{X(t)+dx:.1f}" y="{Y(v)+dy:.1f}" font-size="14" font-weight="bold" fill="{col}">{nm if nm.startswith("higher") else f"{nm} {v:.0f}"}</text>')
s.append(f'<line x1="{X("2026-12-16 04:13"):.1f}" y1="{Y(3670.95):.1f}" x2="{W-p}" y2="{Y(3670.95):.1f}" stroke="#888" stroke-dasharray="6,4"/><text x="{W-p-170}" y="{Y(3670.95)-6:.1f}" font-size="12" fill="#555">level 3 (count over) 3671</text>')
s.append(f'<line x1="{X("2026-12-16 19:45"):.1f}" y1="{Y(3629.94):.1f}" x2="{W-p}" y2="{Y(3629.94):.1f}" stroke="#0a7" stroke-width="2" stroke-dasharray="5,3"/>')
s.append(f'<circle cx="{X("2026-12-16 20:45"):.1f}" cy="{Y(3630.93):.1f}" r="7" fill="#0a7"/><text x="{X("2026-12-16 20:45")+12:.1f}" y="{Y(3630.93)+30:.1f}" font-size="15" font-weight="bold" fill="#0a7">BUY</text>')
open('research/owner_examples_23dec/walk_dec16.html', 'w').write(f'<html><body style="margin:0"><svg width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg" font-family="Arial">' + ''.join(s) + '</svg></body></html>')
