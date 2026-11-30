"""Owner (30 Nov 2026): GRID on the level-strategy direction. Direction = owner_levels2 signals with no stop / no target
(only the opposite signal switches). At each new direction, a grid starts at the entry: `n` levels every `step` $ against
the trade (range = n*step, e.g. 10 x $4 = $40). Each level opens 0.01 when price reaches it and closes at its own
target (+tp). A closed level opens again when price comes back to it. The opposite signal closes everything.
M1 bars: targets checked before new opens in a bar (no open+close in the same bar). $0.10 cost per order, spread on buys.
Returns trades and the worst floating drop (for the min balance)."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd

def periods(tr, end):
    """direction periods from the no-stop trade list (each row ends with a switch; the last direction runs to `end`)."""
    out = [(r.open, r.close, 1 if r.side == 'BUY' else -1) for r in tr.itertuples()]
    if out: out.append((out[-1][1], end, -out[-1][2]))
    return out

def run(m1, per, step=4.0, n=10, tp=20.0, comm=0.10):
    h, l, sp, c, t = m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.c.to_numpy(), m1.index
    closed = []; worst = 0.0; bank = 0.0; peak = 0.0
    for t0, t1, d in per:
        j0, j1 = t.searchsorted(t0), t.searchsorted(t1)
        if j0 >= len(c): break
        e = c[j0 - 1] if j0 else c[0]
        lev = [e - d * step * k for k in range(n)]
        op = [None] * n                                  # entry price of an open order at each level
        for j in range(j0, min(j1, len(c))):
            for k in range(n):                           # targets
                if op[k] is not None:
                    T = op[k] + d * tp
                    if (d == 1 and h[j] >= T) or (d == -1 and l[j] + sp[j] <= T):
                        closed.append((t[j], tp - comm)); bank += tp - comm; op[k] = None
            for k in range(n):                           # opens
                if op[k] is None:
                    if (d == 1 and l[j] + sp[j] <= lev[k]) or (d == -1 and h[j] >= lev[k]):
                        op[k] = lev[k]
            fl = sum(((l[j] - x) if d == 1 else (x - h[j] - sp[j])) for x in op if x is not None)
            peak = max(peak, bank); worst = max(worst, peak - (bank + fl))
        px = c[min(j1, len(c)) - 1]
        for x in op:                                     # switch: close all at the switch price
            if x is not None:
                p = (px - x) * d - comm - (sp[min(j1, len(c)) - 1] if d == -1 else 0)
                closed.append((t[min(j1, len(c)) - 1], p)); bank += p
    return pd.DataFrame(closed, columns=['time', 'pnl']), worst
