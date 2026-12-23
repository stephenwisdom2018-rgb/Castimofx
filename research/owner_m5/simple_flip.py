"""Owner 23 Dec: simple_reentry.py rules + when the OPPOSITE sign triggers (opposite engulfing, then 3 opposite candles),
close all open trades at that close, delete limits, and start a new play the other way at that price (same rules:
limits $20/$40, re-entries, $50 from its entry 1). Opposite engulfing must be: at the line (touch / back across, like the
reversal rule) with --line, or anywhere. Zone ends at the next structure break (then no new trades, no flips).
M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_m5/simple_flip.py [MONTH] [--line] [--noflip]
Dec 1-23 (23 Dec): no flip best overall (all trades won, 8 plays past $40); flip at line ~1/3 less, 6 deep; flip anywhere ~1/2 less, 4 deep."""
import sys; flags = sys.argv[2:]; sys.argv = sys.argv[:2]
sys.path.insert(0, '.'); sys.path.insert(0, 'research'); sys.path.insert(0, 'research/owner_m5')
import contextlib, io, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    import simple_signs as ss
T, S, o, h, l, c, ix, UP, DN = ss.T, ss.S, ss.o, ss.h, ss.l, ss.c, ss.ix, ss.UP, ss.DN
LINE, NOFLIP = '--line' in flags, '--noflip' in flags
res = []
for _, r in T.iterrows():
    n = r.n; x = r.x; t0 = int(r.t); zend = S[n]['done'] if n < len(S) else len(c) - 1; L = S[n - 1]['low'][1]; g = -S[n - 1]['d']
    ev = dict(pnl=0.0, n=n, entries=1, flips=0, win=0, loss=0, open_after=0, deep=0)

    def start(xx, k):
        return dict(x=xx, E1=c[k], best=max(h[k] if xx == 1 else -l[k], c[k] * xx), on=True, state='hold', tpb=None, eb=None,
                    pend=[c[k] - 20 * xx, c[k] - 40 * xx], worst=0)
    P = start(x, t0); trades = [[c[t0], c[t0] + 10 * x, 'lead']]; oe = None      # oe = bar of the opposite engulfing
    for k in range(t0 + 1, min(len(c), t0 + 1440)):
        xx = P['x']; up = (lambda j: c[j] > o[j]) if xx == 1 else (lambda j: c[j] < o[j]); dn = (lambda j: c[j] < o[j]) if xx == 1 else (lambda j: c[j] > o[j])
        eng = UP if xx == 1 else DN; oeng = DN if xx == 1 else UP
        if P['on'] and (k > zend or (xx == 1 and h[k] >= P['E1'] + 50) or (xx == -1 and l[k] <= P['E1'] - 50)): P['on'] = False; P['pend'] = []
        for p in P['pend'][:]:
            if (xx == 1 and l[k] <= p) or (xx == -1 and h[k] >= p):
                tp = trades[-1][0] if trades else p + 10 * xx; trades.append([p, tp, 'limit']); P['pend'].remove(p)
        for tr in trades[:]:
            if (xx == 1 and h[k] >= tr[1]) or (xx == -1 and l[k] <= tr[1]):
                trades.remove(tr); ev['win'] += 1; ev['pnl'] += abs(tr[1] - tr[0]) - 0.2
                if tr[2] == 'lead': P['state'], P['tpb'] = 'wait_red', k
        P['worst'] = max(P['worst'], (P['E1'] - l[k]) if xx == 1 else (h[k] - P['E1']))
        # opposite sign -> close all and flip
        if not NOFLIP and k <= zend and trades:
            if oeng(k) and (not LINE or ((l[k] <= L + 1) if g == 1 else (h[k] >= L - 1)) or (LINE and ((h[k] >= L - 1) if g == 1 else (l[k] <= L + 1)) and False)):
                oe = k
            if oe is not None and k >= oe + 3 and all(dn(j) for j in (k - 2, k - 1, k)):
                for tr in trades: ev['win' if (c[k] - tr[0]) * xx > 0 else 'loss'] += 1; ev['pnl'] += (c[k] - tr[0]) * xx - 0.2
                ev['deep'] += P['worst'] > 40; ev['flips'] += 1; ev['entries'] += 1
                P = start(-xx, k); trades = [[c[k], c[k] - 10 * xx, 'lead']]; oe = None; continue
        if P['on']:
            if P['state'] == 'wait_red' and k > P['tpb'] and dn(k): P['state'] = 'wait_eng'
            elif P['state'] == 'wait_eng' and k > P['tpb'] and eng(k): P['state'], P['eb'] = 'wait3', k
            elif P['state'] == 'wait3' and eng(k) and k > P['eb']: P['eb'] = k
            elif P['state'] == 'wait3' and k >= P['eb'] + 3 and up(k) and up(k - 1) and up(k - 2) and c[k] * xx < P['best']:
                trades.append([c[k], c[k] + 10 * xx, 'lead']); P['pend'] = [c[k] - 20 * xx, c[k] - 40 * xx]; P['state'] = 'hold'; ev['entries'] += 1; oe = None
        P['best'] = max(P['best'], h[k] if xx == 1 else -l[k])
        if not P['on'] and not trades: break
    ev['deep'] += P['worst'] > 40; ev['open_after'] = len(trades); ev['pnl'] += sum((c[k] - tr[0]) * P['x'] - 0.2 for tr in trades); res.append(ev)
R = pd.DataFrame(res)
print(f"{'no flip' if NOFLIP else ('flip at line' if LINE else 'flip anywhere'):14s} entries {R.entries.sum()} | trades won {R.win.sum()} | closed at a loss {R.loss.sum()} | flips {R.flips.sum()} | still open {R.open_after.sum()} | plays past $40 against {R.deep.sum()} | net internal {R.pnl.sum():.0f}")
