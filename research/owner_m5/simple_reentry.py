"""Owner 23 Dec: same zone play continues after a take profit (buy example, sell = mirror).
After the current set's entry trade takes its $10: wait for >= 1 red candle, then a bullish engulfing (owner's engulfing,
after the TP candle; the TP candle never counts), then any 3 green in a row -> new entry at the 3rd close ONLY if that close
is below the highest PRICE (wicks) the play has reached, even past the old TP (owner 23 Dec);
a newer engulfing restarts the 3-candle count. New set = entry (TP $10) + limits $20 / $40 below it (TP = trade above if
still open, else $10); old unfilled limits are deleted, filled trades keep their TP. The zone is over (no new sets, limits
deleted) once price reaches entry 1 + $50, even if it comes back, or when the next structure breaks. No stop yet.
M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_m5/simple_reentry.py [MONTH]   (env SLD stop, GAP limit gap, NLIM limits)
Dec 1-23 (23 Dec): default = smallest account drop ($104, safe $156). Stops $50-70 cut one play but RAISE the account drop to $202-243
and lower the result; 1 limit or wider gaps do not reduce the drop. MAXOPEN=n: max open trades."""
import sys; sys.argv = sys.argv[:2]
sys.path.insert(0, '.'); sys.path.insert(0, 'research'); sys.path.insert(0, 'research/owner_m5')
import contextlib, io, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    import simple_signs as ss
T, S, o, h, l, c, ix, UP, DN = ss.T, ss.S, ss.o, ss.h, ss.l, ss.c, ss.ix, ss.UP, ss.DN
import numpy as np, os
SLD = float(os.environ.get('SLD', 0)); GAP = float(os.environ.get('GAP', 20)); NLIM = int(os.environ.get('NLIM', 2)); MAXOPEN = int(os.environ.get('MAXOPEN', 99))  # owner: max open trades; a limit reached while full is deleted
EQ = np.zeros(len(c) + 1)        # account equity change at 0.01: closed P&L + open P&L (wick-worst), all plays together
res = []
for _, r in T.iterrows():
    n = r.n; x = r.x; E1 = r.E; t0 = int(r.t); zend = S[n]['done'] if n < len(S) else len(c) - 1
    up = (lambda j: c[j] > o[j]) if x == 1 else (lambda j: c[j] < o[j]); dn = (lambda j: c[j] < o[j]) if x == 1 else (lambda j: c[j] > o[j])
    eng = UP if x == 1 else DN
    maxneg = 0.0; stops = 0; trades = [[E1, E1 + 10 * x, 'lead']]; pend = [E1 - GAP * x * (i + 1) for i in range(NLIM)]; best = max(h[t0] if x == 1 else -l[t0], c[t0] * x)
    marks = [(t0, E1, 'entry 1')]; tps = []; sets = 1; zone_on = True; state = 'hold'; tp_bar = None; eng_bar = None; worst = 0; fills = 0
    for k in range(t0 + 1, min(len(c), t0 + 1440)):
        if zone_on and (k > zend or (x == 1 and h[k] >= E1 + 50) or (x == -1 and l[k] <= E1 - 50)):
            zone_on = False; pend = []
        for p in pend[:]:
            if (x == 1 and l[k] <= p) or (x == -1 and h[k] >= p):
                if len(trades) >= MAXOPEN: pend.remove(p); continue
                tp = p + (GAP if trades else 10) * x          # behind an open trade: $20; leading: $10
                trades.append([p, tp, 'limit']); pend.remove(p); fills += 1; marks.append((k, p, 'limit'))
        for tr in trades[:]:
            if (x == 1 and h[k] >= tr[1]) or (x == -1 and l[k] <= tr[1]):
                trades.remove(tr); EQ[k:] += abs(tr[1] - tr[0]) - 0.2
                tps.append((k, tr[1]))
                if tr[2] == 'lead': state, tp_bar = 'wait_red', k
        if SLD and trades:
            ref = max(tr[0] * x for tr in trades) * x          # highest (buy) / lowest (sell) open entry = the set's lead
            if (x == 1 and l[k] <= ref - SLD) or (x == -1 and h[k] >= ref + SLD):
                for tr in trades: EQ[k:] += (ref - SLD * x - tr[0]) * x - 0.2
                trades = []; pend = []; zone_on = False; stops = stops + 1
        worst = max(worst, (E1 - l[k]) if x == 1 else (h[k] - E1))
        fl = sum(((l[k] if x == 1 else h[k]) - tr[0]) * x - 0.2 for tr in trades); EQ[k] += fl; maxneg = min(maxneg, fl)
        # new set logic (only while the zone is on)
        if zone_on:
            if state == 'wait_red' and k > tp_bar and dn(k): state = 'wait_eng'
            elif state == 'wait_eng' and k > tp_bar and eng(k): state, eng_bar = 'wait3', k
            elif state == 'wait3' and eng(k) and k > eng_bar: eng_bar = k            # a newer engulfing restarts the count
            elif state == 'wait3' and k >= eng_bar + 3 and up(k) and up(k - 1) and up(k - 2) and len(trades) < MAXOPEN:
                if c[k] * x < best:                                   # entry below the highest PRICE (wick) the play has reached
                    pend = []; trades.append([c[k], c[k] + 10 * x, 'lead']); pend = [c[k] - GAP * x * (i + 1) for i in range(NLIM)]
                    sets += 1; state = 'hold'; marks.append((k, c[k], f'entry {sets}'))
        best = max(best, h[k] if x == 1 else -l[k])
        if not zone_on and not trades: break
    res.append(dict(stops=stops, maxneg=round(maxneg), marks=marks, tps=tps, end=k, n=n, entry=ix[t0], sets=sets, fills=fills, open_after=len(trades), worst=round(worst, 1)))
R = pd.DataFrame(res); N = len(R)
print('plays', N, '| entries (sets) total', R.sets.sum(), '| plays with re-entries', (R.sets > 1).sum(), '| limits filled', R.fills.sum(),
      '| all closed in profit', (R.open_after == 0).sum(), '| still open', (R.open_after > 0).sum(), '| past $40 against entry 1', (R.worst > 40).sum())
dd = (np.maximum.accumulate(EQ) - EQ).max()
print('stops', R.stops.sum(), '| net internal', round(EQ[-1]), end=' | ')
print('max price run against entry 1', R.worst.max(), '| worst open loss in one play $', -R.maxneg.min(), '| account biggest drop (all plays, closed+open) $', round(dd), '| safe 1.5x $', round(dd * 1.5))
print(R[['n', 'entry', 'worst', 'maxneg', 'fills']].sort_values('maxneg').head(8).to_string(index=False))
print(R.drop(columns=['marks', 'tps', 'end']).sort_values('sets', ascending=False).head(12).to_string(index=False))
if len(sys.argv) > 1 and False: pass
import os
for k_ in [int(v) for v in os.environ.get('DRAW', '').split(',') if v]:
    rr = R[R.n == k_].iloc[0]; s_ = dict(ss.S[k_ - 1]); s_['done'] = max(s_['done'], int(rr.end) + 6)
    pth = f'research/owner_m5/reentry_{k_}.html'; ss.st.draw(ss.b, s_, pth); tx = open(pth).read()
    import re
    tx = re.sub(r' -?\d{4}\.\d\d<', '<', tx); tx = re.sub(r'<circle[^>]*r="7"[^>]*/><text[^>]*>5 break</text>', '', tx)
    i0 = max(0, s_['hi1'][0] - 15); n_ = min(len(ss.b) - 1, s_['done'] + 15) - i0 + 1; W, H, pp = 1100, 520, 55
    d_ = ss.b.iloc[i0:i0 + n_]; hi_, lo_ = d_.high.max() + 1, d_.low.min() - 1
    X = lambda i: pp + (i - i0 + 0.5) * (W - 2 * pp) / n_; Y = lambda v: 45 + (hi_ - v) * (H - 90) / (hi_ - lo_); add = ''
    for (kk, v, lab) in rr.marks:
        col = '#1d4ed8' if lab == 'limit' else '#000'
        add += f'<polygon points="{X(kk)-7:.1f},{Y(v):.1f} {X(kk)+7:.1f},{Y(v)-7:.1f} {X(kk)+7:.1f},{Y(v)+7:.1f}" fill="{col}"/><text x="{X(kk)+9:.1f}" y="{Y(v)+4:.1f}" font-size="12" font-weight="bold" fill="{col}">{lab}</text>'
    for (kk, v) in rr.tps:
        add += f'<circle cx="{X(kk):.1f}" cy="{Y(v):.1f}" r="5" fill="#e69500"/><text x="{X(kk)-6:.1f}" y="{Y(v)-8:.1f}" font-size="11" fill="#e69500">TP</text>'
    open(pth, 'w').write(tx.replace('</svg>', add + '</svg>'))
