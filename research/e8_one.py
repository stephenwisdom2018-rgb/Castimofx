"""Owner's own E8 One $10K (30 Nov 2026): target +$900, FAIL at -$600 from the highest closed balance (dynamic) or a day
at -$400. Bot in prop mode: all engines, constant lot, EA day stop (close all + pause) at -X% of the start.
Challenge started every Monday, closed trades (open losses make it worse). Arg: 2026 or 2025."""
import sys, heapq
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.ladder as LD, research.day_stop as DS

def run(t0, units, daystop=3.0, start=10000.0, tgt=900.0, trail=600.0, dmax=400.0):
    b = start; peak = b; pend = []; day = None; dcl = 0.0; stopped = False
    def close_until(e):
        nonlocal b, peak, dcl, stopped
        while pend and pend[0][0] <= e:
            xx, pp = heapq.heappop(pend); b += pp; dcl += pp
            if not stopped and dcl <= -daystop / 100 * start:
                b -= dcl + daystop / 100 * start; dcl = -daystop / 100 * start; pend.clear(); stopped = True
            if b <= peak - trail: return ('FAIL trail', xx)
            if dcl <= -dmax: return ('FAIL day', xx)
            if b >= start + tgt: return ('PASS', xx)
            peak = max(peak, b)
        return None
    for e, x, p, k in LD.TR:
        if e < t0: continue
        r = close_until(e)
        if r: return r[0], (r[1] - t0).days
        if e.date() != day: day = e.date(); dcl = 0.0; stopped = False
        if stopped: continue
        heapq.heappush(pend, (x, p * units))
    r = close_until(pd.Timestamp('2100-01-01'))
    return (r[0], (r[1] - t0).days) if r else ('open', None)

if __name__ == '__main__':
    mons = pd.date_range(DS.S, DS.E, freq='W-MON')
    for units, ds in ((1, 3.0), (1, 2.0), (2, 3.0)):
        R = [run(m, units, ds) for m in mons]
        ps = [d for s, d in R if s == 'PASS']
        print(DS.Y, f'lot 0.0{units} daystop {ds}%', 'PASS', len(ps), 'FAIL trail', sum(s == 'FAIL trail' for s, _ in R),
              'FAIL day', sum(s == 'FAIL day' for s, _ in R), 'open', sum(s == 'open' for s, _ in R), '/', len(R),
              'median days to pass', np.median(ps) if ps else None, 'average', round(float(np.mean(ps)), 1) if ps else None, 'min', min(ps) if ps else None, 'max', max(ps) if ps else None, flush=True)

def consistency(t0, units=1, days=30, daystop=3.0, start=10000.0, trail=600.0, dmax=400.0):
    """Funded (performance) phase from t0 for `days` calendar days: daily closed profit, fail rules as above.
    Returns total profit, best day, best-day share of the total (E8: must be <= 40%), or the fail."""
    b = start; peak = b; pend = []; day = None; dcl = 0.0; stopped = False; daily = {}; t1 = t0 + pd.Timedelta(days=days)
    def close_until(e):
        nonlocal b, peak, dcl, stopped
        while pend and pend[0][0] <= e:
            xx, pp = heapq.heappop(pend); b += pp; dcl += pp; daily[xx.date()] = daily.get(xx.date(), 0) + pp
            if not stopped and dcl <= -daystop / 100 * start:
                cut = dcl + daystop / 100 * start; b -= cut; daily[xx.date()] -= cut; dcl = -daystop / 100 * start; pend.clear(); stopped = True
            if b <= peak - trail or dcl <= -dmax: return 'FAIL'
            peak = max(peak, b)
        return None
    for e, x, p, k in LD.TR:
        if e < t0: continue
        if e >= t1: break
        if close_until(e): return dict(fail=True)
        if e.date() != day: day = e.date(); dcl = 0.0; stopped = False
        if stopped: continue
        heapq.heappush(pend, (x, p * units))
    if close_until(t1): return dict(fail=True)
    tot = b - start; best = max(daily.values()) if daily else 0
    return dict(fail=False, total=round(tot), best=round(best), share=round(100 * best / tot) if tot > 0 else None)
