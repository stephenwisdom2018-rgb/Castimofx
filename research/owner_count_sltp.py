"""Stop loss / take profit search for the owner's count setups (research/owner_count.py, zones stay = KEEP),
0.01 lot ($1 per $1 move), entry at the close of the cut candle, $0.20 spread per trade, all trades taken (they may
overlap), both hit in one candle = loss, still open after 5 days = closed at market.
Stops: 'low' = $1 beyond the formation low (buy: under the low, sell: above the high), capped at CAP; or fixed $.
M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_count_sltp.py"""
import sys
sys.path.insert(0, '.'); sys.path.insert(0, 'research')
import numpy as np, pandas as pd
import owner_count as oc
oc.KEEP = True
SP, MAXB = 0.20, 5 * 1440


def run(df, S, sl, tp, cap=None):
    """sl: number ($) or 'low'; tp: number ($) or ('rr', k). Returns list of (entry t, exit t, pnl, sl$)"""
    h, l, c = (df[k].to_numpy(float) for k in ('high', 'low', 'close')); out = []
    for s in S:
        d, t0, e = s['d'], s['buy'][0], s['buy'][1]
        if sl == 'low':
            dist = d * (e - s['a'][1]) + 1.0
            if cap is not None: dist = min(dist, cap)
        else: dist = sl
        tpd = dist * tp[1] if isinstance(tp, tuple) else tp
        stop, targ = e - d * dist, e + d * tpd; res = None
        for t in range(t0 + 1, min(len(h), t0 + MAXB)):
            if (d == 1 and l[t] <= stop) or (d == -1 and h[t] >= stop): res = (t, -dist); break
            if (d == 1 and h[t] >= targ) or (d == -1 and l[t] <= targ): res = (t, tpd); break
        if res is None:
            t = min(len(h) - 1, t0 + MAXB - 1); res = (t, d * (c[t] - e))
        out.append((t0, res[0], res[1] - SP, dist, d, e))
    return out


def min_balance(df, T):
    """biggest drop of equity (closed + open trades, minute by minute) from its peak"""
    if not T: return 0.0
    c = df['close'].to_numpy(float); t0 = min(x[0] for x in T); t1 = max(x[1] for x in T)
    eq = np.zeros(t1 - t0 + 2)
    for a, b, pnl, _, d, e in T:
        seg = d * (c[a:b] - e) - SP
        eq[a - t0:b - t0] += seg; eq[b - t0:] += pnl
    peak = np.maximum.accumulate(np.maximum(eq, 0)); return float((peak - eq).max())


if __name__ == '__main__':
    df = oc.load()
    SET = {m: oc.find(df, m)[0] for m in ('2026-11', '2026-12')}
    rows = []
    stops = [('low', None), ('low', 20), ('low', 10), (5, None), (10, None), (15, None), (20, None), (30, None)]
    tps = [5, 10, 15, 20, 30, 40, 60, ('rr', 1), ('rr', 2), ('rr', 3)]
    for sl, cap in stops:
        for tp in tps:
            if isinstance(tp, tuple) and sl != 'low' and tp[1] != 1: pass
            r = {'stop': f'low+1' + (f' max {cap}' if cap else '') if sl == 'low' else f'${sl}',
                 'target': f'{tp[1]}x stop' if isinstance(tp, tuple) else f'${tp}'}
            for m, S in SET.items():
                T = run(df, S, sl, tp, cap); p = [x[2] for x in T]
                r[m] = round(sum(p)); r[m + ' win%'] = round(100 * np.mean([x > 0 for x in p])); r[m + ' dd'] = round(min_balance(df, T))
            rows.append(r)
    t = pd.DataFrame(rows); t['both'] = t['2026-11'] + t['2026-12']
    pd.set_option('display.width', 200)
    print(f"trades Nov {len(SET['2026-11'])}, Dec {len(SET['2026-12'])}")
    print(t.sort_values('both', ascending=False).to_string(index=False))
