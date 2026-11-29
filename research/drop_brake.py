"""Owner (29 Nov): clients see big gross profit but the balance drops back (e.g. $2,040 -> $435). Test lot rules that keep
more of the profit. EA v1.30 ladder (one by one), $300 start every Monday, profits left in, closed trades.
 'now'      : 0.01 < $500, 0.02 to $1,499, then 0.01 per $500
 'per1000'  : 0.01 per $1,000 (0.01 below $2,000)
 'brakeX'   : owner plan, but HALF the lot (min 0.01) while the balance is more than X% below its peak
 'lockX'    : lot from the balance, but never from more than the peak - X% (lot grows slower after a drop)
 'slow'     : 0.01 per $1,000 + brake 20
Report: median end, worst drop from peak (%), median 'kept' = end / peak balance, blown starts. Arg: 2026 or 2025."""
import sys, heapq
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.ladder as LD, research.day_stop as DS

def units(rule, b, peak):
    plan = lambda x, per: (lambda k: 1 if k < 1 else (2 if k < 3 else k))(int(max(x, 0) // per))
    if rule == 'now': return plan(b, 500)
    if rule == 'per1000': return max(1, int(b // 1000))
    if rule.startswith('brake'):
        X = float(rule[5:]); u = plan(b, 500)
        return max(1, u // 2) if b < peak * (1 - X / 100) else u
    if rule == 'slow':
        u = max(1, int(b // 1000)); return max(1, u // 2) if b < peak * 0.8 else u
    return 1

def run(start, t0, rule, lad='stepsboth'):
    b = start; peak = b; pend = []; dd = 0.0
    for e, x, p, k in LD.TR:
        if e < t0: continue
        while pend and pend[0][0] <= e:
            xx, pp = heapq.heappop(pend); b += pp; peak = max(peak, b); dd = max(dd, (peak - b) / peak)
            if b < 3: return dict(dead=True, end=0, peak=peak, dd=1.0)
        if not LD.allowed(lad, b, k): continue
        heapq.heappush(pend, (x, p * min(100, units(rule, b, peak))))
    while pend:
        xx, pp = heapq.heappop(pend); b += pp; peak = max(peak, b); dd = max(dd, (peak - b) / peak)
    return dict(dead=b < 3, end=b, peak=peak, dd=dd)

if __name__ == '__main__':
    mons = pd.date_range(DS.S, DS.E, freq='W-MON')
    for rule in ('now', 'per1000', 'brake20', 'brake30', 'slow'):
        R = [run(300, m, rule) for m in mons]
        print(DS.Y, rule, 'blown', sum(r['dead'] for r in R), '/', len(R), 'median end', round(float(np.median([r['end'] for r in R]))),
              'median worst drop %', round(100 * float(np.median([r['dd'] for r in R]))), 'worst drop %', round(100 * max(r['dd'] for r in R)),
              'median kept % of peak', round(100 * float(np.median([r['end'] / r['peak'] for r in R]))), flush=True)
