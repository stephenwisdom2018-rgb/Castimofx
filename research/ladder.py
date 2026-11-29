"""Owner (29 Nov): start in small mode (legs only, target $10, stop $3, one at a time) and add modes as the balance
grows. Ladders (closed balance at each entry decides; falls back if the balance drops):
  'jump T'  : below T small mode, from T ALL engines (Robust+ day rule + legs + M5 3-green v2 + M5 chain)
  'steps'   : small < $300 <= + Robust+ < $500 <= + legs (normal) + 3-green < $800 <= + chain (small mode off from $500)
Lot 0.01 below $500, 0.02 from $500 to $1,499, 0.03 at $1,500, +0.01 per $500 (max 1.00), fixed at entry. Account started on every Monday; ruined below $3.
Closed trades (open losses make it a bit worse). Arg: 2026 or 2025."""
import sys, heapq
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.day_stop as DS, research.all_engines as A, research.small_mode as SM

base, L, G3, CH = A.engines(); S = SM.small()
TR = sorted([(e, x, p, 'S') for e, x, p in S] + [(e, x, p, 'R') for e, x, p in base] + [(e, x, p, 'L') for e, x, p in L] +
            [(e, x, p, 'G') for e, x, p in G3] + [(e, x, p, 'C') for e, x, p in CH])

def allowed(lad, b, k):
    if lad == 'small': return k == 'S'
    if lad == 'all': return k != 'S'
    if lad.startswith('jump'):
        T = float(lad.split()[1]); return (k == 'S') if b < T else (k != 'S')
    if lad.startswith('one'):                    # 'one ORDER STEP': from $200 add one engine every STEP dollars
        _, order, step = lad.split(); step = float(step); on = 0 if b < 200 else min(4, 1 + int((b - 200) // step))
        act = set(order[:on])
        if 'L' not in act: act.add('S')            # small legs until the normal legs come in
        return k in act
    if lad == 'stepsboth':                       # one by one + small legs always: $200 R, $300 L, $400 G, $500 C
        on = {'S'} | ({'R'} if b >= 200 else set()) | ({'L'} if b >= 300 else set()) | ({'G'} if b >= 400 else set()) | ({'C'} if b >= 500 else set())
        return k in on
    if lad == 'both300':                  # v1.27: small legs always, ALL modes (normal legs too) from $300
        return k == 'S' or b >= 300
    if lad == 'r200 all300':                   # owner 29 Nov: small < $200, + Robust+ at $200, ALL modes at $300
        if b < 200: return k == 'S'
        if b < 300: return k in 'SR'
        return k != 'S'
    if lad == 'steps':
        if b < 300: return k == 'S'
        if b < 500: return k in 'SR'
        if b < 800: return k in 'RLG'
        return k != 'S'

def run(lad, start, t0, per=500.0, ruin=3.0, maxu=100):
    """maxu: biggest lot in 0.01 units (100 = 1.00 lot, so balances do not compound into the millions)."""
    b = start; pend = []; low = b; peak = b; dd = 0; mo = {}; n = 0; hit = {}
    for e, x, p, k in TR:
        if e < t0: continue
        while pend and pend[0][0] <= e:
            xx, pp = heapq.heappop(pend); b += pp; low = min(low, b); peak = max(peak, b); dd = max(dd, peak - b)
            mo[xx.strftime('%Y-%m')] = round(b)
            for lv in (300, 500, 1000, 5000, 10000):
                if b >= lv and lv not in hit: hit[lv] = str(xx.date())
            if b < ruin: return dict(dead=True, end=0, low=round(low), dd=round(dd), months=mo, n=n, hit=hit)
        if not allowed(lad, b, k): continue
        k_ = int(max(b, 0) // per); u = min(maxu, 1 if k_ < 1 else (2 if k_ < 3 else k_))   # owner: 0.01 <$500, 0.02 to $1,499, 0.03 at $1,500, +0.01/$500
        heapq.heappush(pend, (x, p * u)); n += 1
    while pend:
        xx, pp = heapq.heappop(pend); b += pp; low = min(low, b); peak = max(peak, b); dd = max(dd, peak - b)
        mo[xx.strftime('%Y-%m')] = round(b)
        if b < ruin: return dict(dead=True, end=0, low=round(low), dd=round(dd), months=mo, n=n, hit=hit)
    return dict(dead=False, end=round(b), low=round(low), dd=round(dd), months=mo, n=n, hit=hit)

if __name__ == '__main__':
    mons = pd.date_range(DS.S, DS.E, freq='W-MON')
    lads = ['jump 300', 'both300']
    for lad in lads:
        for start in (100, 160):
            r = run(lad, start, pd.Timestamp(DS.S))
            alive = [run(lad, start, m) for m in mons]
            surv = sum(not a['dead'] for a in alive)
            print(DS.Y, lad, start, 'JAN', {k: r[k] for k in ('dead', 'end', 'low', 'dd', 'n')}, 'SURVIVE', f'{surv}/{len(mons)}',
                  'MEDIAN_END', round(float(np.median([a['end'] for a in alive]))), 'HIT', r['hit'], 'M', r['months'], flush=True)
