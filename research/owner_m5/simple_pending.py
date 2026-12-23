"""Owner 23 Dec: the simple-sign trades (simple_signs.py, owner's engulfing) + entry 2 and 3 as PENDING orders $20 and $40
against entry 1. TP: entry 1 $10; a pending that fills while a trade above it is open targets that trade's price ($20),
otherwise it leads and targets $10. Pendings deleted when price runs $50 our way from entry 1 or the next zone starts.
No stop (not given yet). Outcome per play: all closed in profit, or trades still open after 5 days.
M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_m5/simple_pending.py [MONTH]"""
import sys; sys.argv = sys.argv[:2]
sys.path.insert(0, '.'); sys.path.insert(0, 'research'); sys.path.insert(0, 'research/owner_m5')
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import simple_signs as ss
T, S, h, l, c, ix = ss.T, ss.S, ss.h, ss.l, ss.c, ss.ix
res = []
for _, r in T.iterrows():
    n = r.n; x = r.x; E = r.E; t0 = int(r.t)
    zend = S[n]['done'] if n < len(S) else len(c) - 1          # next structure's break (S is 0-based, n is 1-based)
    trades = [[E, E + 10 * x]]; pend = [E - 20 * x, E - 40 * x]; worst = 0; filled = 0
    for k in range(t0 + 1, min(len(c), t0 + 1440)):
        if k > zend or (x == 1 and h[k] >= E + 50) or (x == -1 and l[k] <= E - 50): pend = []
        for p in pend[:]:
            if (x == 1 and l[k] <= p) or (x == -1 and h[k] >= p):
                tp = (trades[-1][0] if trades else p + 10 * x); trades.append([p, tp]); pend.remove(p); filled += 1
        for tr in trades[:]:
            if (x == 1 and h[k] >= tr[1]) or (x == -1 and l[k] <= tr[1]): trades.remove(tr)
        worst = max(worst, (E - l[k]) if x == 1 else (h[k] - E))
        if not trades and not pend: break
    res.append(dict(n=n, entry=ix[t0], filled=filled, open_after=len(trades), worst=round(worst, 1)))
import pandas as pd
R = pd.DataFrame(res); N = len(R)
clean = (R.open_after == 0).sum()
print('plays', N, '| all closed in profit', clean, f'({clean/N*100:.0f}%)', '| needed entry 2', (R.filled >= 1).sum(), '| needed entry 3', (R.filled >= 2).sum(),
      '| still open after 5 days', (R.open_after > 0).sum(), f'({(R.open_after > 0).mean()*100:.0f}%)', '| went past $40 against', (R.worst > 40).sum())
print(R[R.open_after > 0].to_string(index=False))
