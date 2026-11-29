"""Owner (29 Nov): prop account where the bot sees SHARE % of the balance as its tradable balance and applies the owner
lot plan to it (0.01 < $500, 0.02 to $1,499, 0.03 at $1,500, +0.01 per $500). All engines on (prop: no ladder, small legs
too). Day stop: no new trades after the day's closed loss reaches 3% of the start; max stop at -8% of the start.
FAIL = equity (closed) at -10% of the start, or a day at -4% (closed trades; open losses make it worse).
Every Monday a new challenge starts. Arg: 2026 or 2025."""
import sys, heapq
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import pandas as pd, numpy as np
import research.ladder as LD, research.day_stop as DS

def lot_units(tb, per=500.0):
    k = int(max(tb, 0) // per); return 1 if k < 1 else (2 if k < 3 else k)

def run(start, share, t0, day_stop=3.0, max_stop=8.0, grow=True, eqstop=False):
    """eqstop: like the EA's prop mode - at -day_stop % for the day EVERYTHING is closed (day loss capped at -3%, the open
    trades of that moment are dropped) and the bot pauses until the next day. Approximation from closed trades."""
    b = start; pend = []; day = None; dstart = b; dclosed = 0; stopped = False; dead = False
    worst_day = 0; peak = b; dd = 0; fail = None; days_stopped = 0
    def close_until(e):
        nonlocal b, dclosed, peak, dd, fail, stopped
        while pend and pend[0][0] <= e:
            xx, pp, dy = heapq.heappop(pend); b += pp
            dclosed += pp
            if eqstop and not stopped and dclosed <= -day_stop / 100 * start:
                b -= dclosed + day_stop / 100 * start; dclosed = -day_stop / 100 * start
                pend.clear(); stopped = True                      # close everything, pause for the day
            peak = max(peak, b); dd = max(dd, peak - b)
            if fail is None and b <= start * 0.90: fail = ('max 10%', str(xx.date()))
    for e, x, p, k in LD.TR:
        if e < t0: continue
        close_until(e)
        if e.date() != day:
            if day is not None: worst_day = min(worst_day, dclosed)
            if day is not None and fail is None and dclosed <= -0.04 * start: fail = ('day 4%', str(day))
            day = e.date(); dclosed = 0; stopped = False
        if b <= start * (1 - max_stop / 100): dead = True
        if dead: continue
        if dclosed <= -day_stop / 100 * start or stopped:
            if not stopped: days_stopped += 1
            stopped = True
        if stopped: continue
        tb = (b if grow else start) * share / 100
        heapq.heappush(pend, (x, p * lot_units(tb), e.date()))
    close_until(pd.Timestamp('2100-01-01'))
    worst_day = min(worst_day, dclosed)
    return dict(profit_pct=round(100 * (b - start) / start, 1), dd_pct=round(100 * dd / start, 1), worst_day_pct=round(100 * worst_day / start, 1),
                fail=fail, days_stopped=days_stopped, lot=lot_units(start * share / 100) / 100)

if __name__ == '__main__':
    mons = pd.date_range(DS.S, DS.E, freq='W-MON')
    grow = '--grow' in open('/proc/self/cmdline').read()       # default: CONSTANT lot (as the EA's prop mode)
    eq = '--eq' in open('/proc/self/cmdline').read()
    for start in (10000, 25000, 50000, 100000):
        for share in (4, 6, 8, 10):
            r = run(start, share, pd.Timestamp(DS.S), grow=grow, eqstop=eq)
            al = [run(start, share, m, grow=grow, eqstop=eq) for m in mons]
            nf = sum(a['fail'] is not None for a in al)
            print(DS.Y, start, f'share{share}', 'JAN', r, 'STARTS FAILED', f'{nf}/{len(al)}',
                  'MEDIAN_PROFIT%', round(float(np.median([a['profit_pct'] for a in al])), 1), flush=True)
