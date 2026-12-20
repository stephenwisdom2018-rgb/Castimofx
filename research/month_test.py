"""One month, the owner's two model structures (research/picture_v3.py), trade by trade.
Trade: stop $10, target $50, one re-entry at the same price after a stop. Also: did it reach its target zone
(F for a buy below G2/G1, G1 for a sell above F) before breaking the low/high made in the zone?
python research/month_test.py 2026-11"""
import sys
sys.path.insert(0, '.'); sys.path.insert(0, 'research')
import pandas as pd
from castimofx import load_csv
import picture_v3 as v3
from zone_reentry import play, reentry
import zone_structure as z

month = sys.argv[1] if len(sys.argv) > 1 else '2026-11'
if len(sys.argv) > 2: v3.LEAD = sys.argv[2] == '1'
if len(sys.argv) > 3: v3.FTRADE = sys.argv[3] == '1'
df = load_csv('data/XAUUSDb_M1_2025-12_2026-11.csv')
h, l = df.high.to_numpy(float), df.low.to_numpy(float)
ph, pl = z.pivots(h, l, 3)
rows, seen = [], set()
for a in sorted(v3.find(df), key=lambda a: a['buy'][0]):
    t, e = a['buy']; d = a['d']
    o = df.open.iat[t]
    e = max(e, o) if d == 1 else min(e, o)   # a gap at the open fills at the open price
    if df.index[t].strftime('%Y-%m') != month or (t, d) in seen:
        continue
    seen.add((t, d))
    p, k = play(t, d, e, 10, 50, h, l)
    re = ''
    tot = p
    if p < 0:
        r = reentry(k, d, e, 'A', h, l, ph, pl)
        if r:
            p2, _ = play(r[0], d, r[1], 10, 50, h, l); tot += p2; re = f'{p2:+.0f}'
    # valid: reach F (buy) / G1 (sell) before breaking the extreme made in the zone (I)
    tgt = a['F'] if a['case'] != 'F sell' else a['G1'][1]
    bot = a['I'][1]; valid = '-'
    for j in range(t, min(len(h), t + 30 * 1440)):
        if (l[j] < bot) if d == 1 else (h[j] > bot): valid = 'no'; break
        if (h[j] >= tgt) if d == 1 else (l[j] <= tgt): valid = 'YES'; break
    rows.append(dict(time=df.index[t].strftime('%d %b %H:%M'), trade=('BUY' if d == 1 else 'SELL'),
                     model={'G1': 'below G1' if d == 1 else 'above G1', 'G2': 'below G2' if d == 1 else 'above G2', 'F sell': 'above F' if d == -1 else 'below F'}[a['case']], entry=round(e, 2), zone=round(a['Z'][1], 2), first=f'{p:+.0f}', re=re,
                     total=round(tot), valid=valid))
r = pd.DataFrame(rows)
print(r.to_string(index=False))
print(f"\n{len(r)} trades | first trade won {(r['first'].str.startswith('+50')).sum()} | total ${r.total.sum():+.0f} at 0.01 | valid {(r.valid=='YES').sum()} of {(r.valid!='-').sum()}")
