"""Owner's MT5 check (29 Nov): every month started from $300 (to month end): 7/11 profit, 4 lose, 2 wiped, others ~$41-$50.
Same in Python (EA v1.30 ladder + lot plan, closed trades) and fixes for a small account in a bad month:
 'now'     : ladder one by one ($200 R, $300 L, $400 G, $500 C) + owner lot plan
 'later'   : engines join later: R $300, L $500, G $800, C $1,200
 'dayX'    : now + no new trades for the day after -$X closed (while balance < $1,000)
 'weekX'   : now + no new trades for the rest of the week after -$X closed (while balance < $1,000)
 'floor'   : now + below $250 small legs only (stop $3) until back above $300
Arg: 2026 or 2025."""
import sys, heapq
sys.path.insert(0, '.')
ARGS = sys.argv[:]
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.ladder as LD, research.day_stop as DS

def ok(rule, b, k, low_mode):
    if rule == 'later':
        on = {'S'} | ({'R'} if b >= 300 else set()) | ({'L'} if b >= 500 else set()) | ({'G'} if b >= 800 else set()) | ({'C'} if b >= 1200 else set())
        return k in on
    if rule == 'floor' and low_mode: return k == 'S'
    return LD.allowed('stepsboth', b, k)

def run(start, t0, t1, rule):
    b = start; pend = []; low = b; dayp = {}; weekp = {}; low_mode = False; daily = {}; run.daily = daily
    X = float(rule[3:]) if rule.startswith('day') else (float(rule[4:]) if rule.startswith('week') else (float(rule[3:]) if rule.startswith('pct') else 0))
    dstart = {}
    if rule.startswith('two'): X = 0
    for e, x, p, k in LD.TR:
        if e < t0: continue
        if e >= t1: break
        while pend and pend[0][0] <= e:
            xx, pp = heapq.heappop(pend); b += pp; low = min(low, b)
            daily[xx.date()] = b; dayp[xx.date()] = dayp.get(xx.date(), 0) + pp; wk = xx.isocalendar()[:2]; weekp[wk] = weekp.get(wk, 0) + pp
            if b < 250: low_mode = True
            if b >= 300: low_mode = False
            if b < 3: return 0.0, low
        dstart.setdefault(e.date(), b)
        if rule.startswith('pct') and dayp.get(e.date(), 0) <= -X / 100 * dstart[e.date()]: continue
        if rule.startswith('two'):                       # 'twoA_B': -A% a day while the day started below $1,000, -B% above
            A_, B_ = (float(v) for v in rule[3:].split('_')); lim = A_ if dstart[e.date()] < 1000 else B_
            if dayp.get(e.date(), 0) <= -lim / 100 * dstart[e.date()]: continue
        if rule.startswith('day') and b < 1000 and dayp.get(e.date(), 0) <= -X: continue
        if rule.startswith('week') and b < 1000 and weekp.get(e.isocalendar()[:2], 0) <= -X: continue
        if not ok(rule, b, k, low_mode): continue
        kk = int(max(b, 0) // 500); u = 1 if kk < 1 else (2 if kk < 3 else kk)
        heapq.heappush(pend, (x, p * min(100, u)))
    while pend:                                   # trades opened in the month close as they would
        xx, pp = heapq.heappop(pend); b += pp; low = min(low, b)
        if b < 3: return 0.0, low
    return b, low

if __name__ == '__main__':
    months = pd.date_range(DS.S, DS.E, freq='MS')
    rules = tuple(ARGS[2].split(',')) if len(ARGS) > 2 else ('now', 'later', 'day30', 'day50', 'week60', 'week100', 'floor')
    res = {r: [] for r in rules}
    for m in months:
        m2 = min(m + pd.offsets.MonthBegin(1), pd.Timestamp(DS.E))
        for r in rules: res[r].append(run(300, m, m2, r))
    print(DS.Y, 'MONTHS', [str(m.date())[:7] for m in months])
    for r in rules:
        ends = [round(e) for e, _ in res[r]]
        print(DS.Y, r, 'ends', ends, 'profit months', sum(e > 300 for e in ends), '/', len(ends), 'wiped(<$60)', sum(e < 60 for e in ends),
              'total', sum(e - 300 for e in ends), 'lowest', [round(l) for _, l in res[r]], flush=True)
