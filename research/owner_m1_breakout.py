"""Owner (30 Nov 2026): shift everything one timeframe down. Lines = M1 RSI14 swing lines (32/68), signals on M1 first,
M5 as the confirmation (M5 only adds signals M1 did not give). BREAKOUT only: BUY at swing-HIGH lines, SELL at swing-LOW
lines. Target 10 pips = $1. One trade at a time, 0.01, $0.10 cost, spread on buys. 1 Oct - 25 Nov 2026."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import numpy as np, pandas as pd
import research.apostle as A, research.owner_levels as O, research.owner_levels2 as V
m1 = A.load().loc['2026-08-15':]; mh, ml, ms, mt = m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.index
B = {1: O.bars(m1, 1), 5: O.bars(m1, 5)}; lines = O.make_lines(B[1])
sig = V.signals_tf(B, lines, '2026-10-01', '2026-11-26', tfs=(1, 5))
sel = []; seen = set()
for s in sig:
    if s['kind'] == ('high' if s['d'] == 1 else 'low') and (s['time'], s['d']) not in seen: sel.append(s); seen.add((s['time'], s['d']))

def trade(sel, sl, tp, comm=0.10):
    busy = pd.Timestamp(0); rows = []
    for s in sel:
        if s['time'] < busy: continue
        d = s['d']; j = mt.searchsorted(s['time']); e = s['entry'] + (ms[j] if d == 1 else 0); S_, T = e - d * sl, e + d * tp
        hs = (ml[j:] <= S_) if d == 1 else (mh[j:] + ms[j:] >= S_); ht = (mh[j:] >= T) if d == 1 else (ml[j:] + ms[j:] <= T)
        a = int(np.argmax(hs)) if hs.any() else 10**9; b = int(np.argmax(ht)) if ht.any() else 10**9
        if a == b == 10**9: break
        k = min(a, b); adv = ((ml[j:j + k + 1] - e).min() if d == 1 else (e - mh[j:j + k + 1] - ms[j:j + k + 1]).min())
        rows.append((s['time'], tp - comm if b < a else -sl - comm, adv)); busy = mt[j + k]
    return pd.DataFrame(rows, columns=['time', 'pnl', 'worst'])

def stats(t):
    eq = t.pnl.cumsum().to_numpy(); base = np.r_[0, eq][:-1]; peak = np.maximum.accumulate(np.r_[0, eq])[:-1]
    return len(t), round(100 * (t.pnl > 0).mean()), round(t.pnl.sum()), round((peak - (base + t.worst.to_numpy())).max())

if __name__ == '__main__':
    print('lines', len(lines), 'signals', len(sig), 'breakout', len(sel))
    for sl in (1, 2, 3, 5, 10):
        t = trade(sel, sl, 1.0); w = t.set_index('time').pnl.resample('W-SUN').sum()
        print('SL', sl, 'TP 1', stats(t), [int(round(x)) for x in w])
