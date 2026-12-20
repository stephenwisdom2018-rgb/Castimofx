"""Owner idea (20 Dec 2026): the A-F picture trades (research/picture_v3.py, as in month_test.py),
ONE trade at a time, NO stop loss. An opposite signal closes the open trade and opens the new one.
Same-side signals while a trade is open are ignored. TP $40 (owner's TP) or no TP (--notp).
0.01 lot ($1 move = $1). Floating drop measured with bar highs/lows.
python research/one_trade_flip.py 2026-11 [--notp]"""
import sys
sys.path.insert(0, '.'); sys.path.insert(0, 'research')
import pandas as pd
from castimofx import load_csv
import picture_v3 as v3

month = sys.argv[1] if len(sys.argv) > 1 else '2026-11'
TP = None if '--notp' in sys.argv else 40.0
df = load_csv('data/XAUUSDb_M1_2025-12_2026-11.csv')
h, l, o, c = (df[k].to_numpy(float) for k in ('high', 'low', 'open', 'close'))
sig = {}
for a in v3.find(df):
    t, e = a['buy']; d = a['d']
    if df.index[t].strftime('%Y-%m') != month: continue
    e = max(e, o[t]) if d == 1 else min(e, o[t])
    sig.setdefault(t, (d, e))
ts = sorted(sig)
end = max(i for i in range(len(df)) if df.index[i].strftime('%Y-%m') == month)

trades, pos = [], None
closed = 0.0; peak = 0.0; maxdd = 0.0; low = 0.0
for i in range(ts[0], end + 1):
    if pos and TP is not None:   # TP inside this bar (from the bar after entry)
        tgt = pos['e'] + pos['d'] * TP
        if i > pos['t'] and ((h[i] >= tgt) if pos['d'] == 1 else (l[i] <= tgt)):
            trades.append(dict(pos, x=tgt, xt=i, pnl=TP, how='TP')); closed += TP; pos = None
    if i in sig:
        d, e = sig[i]
        if pos and pos['d'] != d:
            p = (e - pos['e']) * pos['d']
            trades.append(dict(pos, x=e, xt=i, pnl=p, how='flip')); closed += p; pos = None
        if not pos:
            pos = dict(t=i, d=d, e=e)
    fl = 0.0
    if pos:
        worst = l[i] if pos['d'] == 1 else h[i]
        fl = (worst - pos['e']) * pos['d']
    eq = closed + fl; peak = max(peak, closed); maxdd = max(maxdd, peak - eq); low = min(low, eq)
if pos:
    p = (c[end] - pos['e']) * pos['d']
    trades.append(dict(pos, x=c[end], xt=end, pnl=p, how='open at end'))

r = pd.DataFrame(trades)
r['open'] = [df.index[t].strftime('%d %b %H:%M') for t in r.t]
r['side'] = r.d.map({1: 'BUY', -1: 'SELL'})
print(r[['open', 'side', 'e', 'x', 'how', 'pnl']].round(2).to_string(index=False))
print(f"\nsignals {len(ts)} | trades {len(r)} | wins {(r.pnl > 0).sum()} | net ${r.pnl.sum():+.0f} | "
      f"worst trade ${r.pnl.min():+.0f} | biggest drop ${maxdd:.0f} | lowest ${low:+.0f}")
