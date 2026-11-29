"""Owner (29 Nov): how many days until a $300 account makes $40 a day with our bot (EA v1.30 one-by-one ladder
'stepsboth' + owner lot plan), profits left in. 'Reached' = first day when the average of the last 10 trading days >= $40.
Account started on every Monday. Arg: 2026 or 2025."""
import sys, heapq
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.ladder as LD, research.day_stop as DS

def run(start, t0, lad='stepsboth', per=500.0):
    b = start; pend = []; day = {}; low = b
    for e, x, p, k in LD.TR:
        if e < t0: continue
        while pend and pend[0][0] <= e:
            xx, pp = heapq.heappop(pend); b += pp; low = min(low, b); day[xx.normalize()] = day.get(xx.normalize(), 0) + pp
            if b < 3: return None, low
        if not LD.allowed(lad, b, k): continue
        k_ = int(max(b, 0) // per); u = min(100, 1 if k_ < 1 else (2 if k_ < 3 else k_))
        heapq.heappush(pend, (x, p * u))
    while pend:
        xx, pp = heapq.heappop(pend); b += pp; low = min(low, b); day[xx.normalize()] = day.get(xx.normalize(), 0) + pp
    d = pd.Series(day).sort_index().reindex(pd.bdate_range(t0, DS.E), fill_value=0)
    return d, low

if __name__ == '__main__':
    out = []
    for m in pd.date_range(DS.S, DS.E, freq='W-MON'):
        d, low = run(300, m)
        if d is None: out.append((str(m.date()), 'BLOWN', None, round(low))); continue
        r = d.rolling(10).mean(); hit = r[r >= 40]
        days = (len(d.loc[:hit.index[0]]) if len(hit) else None)
        out.append((str(m.date()), 'ok', days, round(low)))
        if m == pd.date_range(DS.S, DS.E, freq='W-MON')[0]:
            w = d.resample('W-FRI').sum(); bal = 300 + d.cumsum()
            print(DS.Y, 'JAN WEEKS', [(str(k.date())[5:], round(v), round(bal.loc[:k].iloc[-1])) for k, v in w.items()], flush=True)
    print(DS.Y, 'STARTS', out, flush=True)
    ok = [o[2] for o in out if o[1] == 'ok' and o[2]]
    print(DS.Y, 'SUMMARY starts', len(out), 'blown', sum(o[1] == 'BLOWN' for o in out), 'reached', len(ok),
          'median days', np.median(ok) if ok else None, 'min', min(ok) if ok else None, 'max', max(ok) if ok else None, flush=True)
