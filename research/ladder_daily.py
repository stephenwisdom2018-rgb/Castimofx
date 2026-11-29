"""Owner (29 Nov): daily outlook of EA v1.25 from $100 (ladder 'one RLGC 100' + lot plan v2), closed trades.
Arg: 2026 or 2025."""
import sys, heapq
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import pandas as pd
import research.ladder as LD, research.day_stop as DS

def daily(start=100.0, lad='one RLGC 100', per=500.0, maxu=100):
    b = start; pend = []; rows = []
    def close_until(e):
        nonlocal b
        while pend and pend[0][0] <= e:
            xx, pp = heapq.heappop(pend); b += pp; rows.append((xx, pp, b))
    for e, x, p, k in LD.TR:
        close_until(e)
        if not LD.allowed(lad, b, k): continue
        k_ = int(max(b, 0) // per); u = min(maxu, 1 if k_ < 1 else (2 if k_ < 3 else k_))
        heapq.heappush(pend, (x, p * u))
    close_until(pd.Timestamp('2100-01-01'))
    s = pd.DataFrame(rows, columns=['t', 'p', 'b']).set_index('t')
    d = s.p.groupby(s.index.normalize()).sum().reindex(DS.DAYS, fill_value=0)
    bal = s.b.groupby(s.index.normalize()).last().reindex(DS.DAYS).ffill().fillna(start)
    return d, bal

if __name__ == '__main__':
    d, bal = daily()
    print(DS.Y, 'DAYS', [(str(k.date()), round(v), round(bal[k])) for k, v in d.items()][:45], flush=True)
    for lo, hi in ((0, 500), (500, 1500), (1500, 1e12)):
        m = (bal.shift(1).fillna(100) >= lo) & (bal.shift(1).fillna(100) < hi); x = d[m]
        if len(x): print(DS.Y, 'BAND', lo, hi, dict(days=len(x), green=int((x > 0).sum()), red=int((x < 0).sum()), avg=round(x.mean(), 1),
                 best=round(x.max()), worst=round(x.min())), flush=True)
    print(DS.Y, 'ALL', dict(days=len(d), green=int((d > 0).sum()), red=int((d < 0).sum()), flat=int((d == 0).sum())), flush=True)
