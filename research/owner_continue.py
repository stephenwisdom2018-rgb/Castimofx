"""Owner (30 Nov 2026): trade the level points as CONTINUATION only (no reversal trades). Two readings:
A) trend = the dominant direction (owner_levels2 no-stop switches); only LATER signals in that same direction are traded
   (the switch signal itself = reversal, not traded).
B) breakout: BUY only at a swing-HIGH line (price broke up through old resistance), SELL only at a swing-LOW line.
One trade at a time, stop $sl, target $tp, 0.01, $0.10 cost, spread on buys. 1 Oct - 25 Nov 2026."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import numpy as np, pandas as pd
import research.apostle as A, research.owner_levels as O, research.owner_levels2 as V, research.owner_grid as G
m1 = A.load().loc['2026-08-01':]; mh, ml, ms, mt = m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.index
B = {5: O.bars(m1, 5), 15: O.bars(m1, 15)}; lines = O.make_lines(B[5]); kind = {round(x[1], 2): x[0] for x in lines}
sig = V.signals(B, lines, '2026-10-01', '2026-11-26')
per = G.periods(V.simulate(m1, sig, 1e6, 1e6, 1e6), m1.index[-1])

def dom(t):
    for a, b, d in per:
        if a < t <= b: return d, a
    return 0, None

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

selA = []; seen = set()
for s in sig:
    d, a = dom(s['time'])
    if d == s['d'] and s['time'] > a and (s['time'], s['d']) not in seen: selA.append(s); seen.add((s['time'], s['d']))
selB = []; seen = set()
for s in sig:
    if kind.get(s['line']) == ('high' if s['d'] == 1 else 'low') and (s['time'], s['d']) not in seen: selB.append(s); seen.add((s['time'], s['d']))
if __name__ == '__main__':
    for name, sel in (('A', selA), ('B', selB)):
        for sl, tp in ((10, 20), (10, 30), (10, 40)):
            t = trade(sel, sl, tp); w = t.set_index('time').pnl.resample('W-SUN').sum()
            print(name, sl, tp, stats(t), [int(round(x)) for x in w])
