"""Owner 24 Dec: better entries / gross loss too big. Tests on the same 2026 trades (research/late_entry.py):
confirmation +$X entries, candle-close confirmation, better-price limits, break-even, close-on-opposite, and SKIP OPPOSITE
(no new trade against an already open trade). Then the new ladder (below $500 main + chain max 3, from $500 all, max 5)."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.late_entry as L
T = L.T; tt, oo, dd, pp, en = T.t.to_numpy(), T.out.to_numpy(), T.d.to_numpy(), T.pnl.to_numpy(), T.eng.to_numpy()
def lot(b): return 1 if b < 500 else (2 if b < 1500 else int(b // 500))
def lad(S0, i0, skip, t1=None):
    bal = S0; low = S0; pend = []
    for j in range(i0, len(tt) if t1 is None else t1):
        while pend and pend[0][0] <= tt[j]:
            bal += pend.pop(0)[1]; low = min(low, bal)
            if bal <= 0: return 0, low, True
        big = bal >= 500
        if not big and en[j] not in ('main', 'chain'): continue
        if len(pend) >= (5 if big else 3): continue
        if skip and any(q[2] != dd[j] for q in pend): continue
        pend.append((oo[j], pp[j] * lot(bal), dd[j])); pend.sort(key=lambda q: q[0])
    lim = None if t1 is None else tt[t1 - 1]
    for o, p, _ in pend:
        if lim is not None and o > lim: continue
        bal += p; low = min(low, bal)
        if bal <= 0: return 0, low, True
    return bal, low, False
if __name__ == '__main__':
    starts = [int(np.searchsorted(tt, d)) for d in sorted(set(T.t.dt.normalize().to_numpy()))]
    for skip in (False, True):
        for S0 in (100, 200, 300):
            R = [lad(S0, i, skip) for i in starts]
            print('skip opposite' if skip else 'normal', S0, 'blown', sum(r[2] for r in R), '/', len(R), 'low<50', sum(r[1] < 50 for r in R), flush=True)
    for mth in pd.date_range('2026-01-01', '2026-12-01', freq='MS'):
        i0 = int(np.searchsorted(tt, np.datetime64(mth))); i1 = int(np.searchsorted(tt, np.datetime64(mth + pd.offsets.MonthBegin(1))))
        a = lad(300, i0, False, i1); b = lad(300, i0, True, i1)
        print(f"{mth:%b}|{a[0]:,.0f}|{b[0]:,.0f} low {b[1]:,.0f}{' BLOWN' if b[2] else ''}")
# RESULTS 24 Dec (0.01, max 5): now +11,509 PF 1.61 gross loss 18,776; confirm +$1 +11,993 PF 1.68; candle confirms worse
#   (+9,656 to +10,294); better price -$1..5 worse (+7,945 to +9,094); break-even +10..30 worse (+7,214 to +9,757);
#   close opposite & take new +5,929; SKIP OPPOSITE +10,658, PF 1.91, gross loss 11,728 (-37%), 1,449 trades (-36%).
# Ladder (new) any-day starts: normal $300 1 blown; SKIP OPPOSITE $300 13 blown (opposite trades act as a hedge) -> rejected.
#   CONFIRM +$1 (buy stop $1 past the signal, skip if stopped first): $300 0/253 blown, $200 7, $100 52 (normal 1/10/59),
#   +$11,993 at 0.01, PF 1.68, drop $389. Best entry change found; needs EA work (stop order +$1) - not built.
