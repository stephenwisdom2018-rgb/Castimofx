"""Owner 24 Dec: RAPID board. Once the zone is confirmed (first engulfing + 3 sign, simple_signs T rows), trade ONLY its direction,
one trade at a time, small stop, re-enter after every stop/TP on a small pull back: an opposite candle, then a candle our way closing
past its high (buy) / low (sell), price still on our side of the zone line. Zone over at its end (z1).
env: SL (stop $), TP ($), TRAIL (0 = off; else trail $ once +TRAIL), M (month)."""
import os, sys, contextlib, io
import numpy as np
sys.path[:0] = ['.', 'research', 'research/owner_m5']
SL = float(os.environ.get('SL', 5)); TP = float(os.environ.get('TP', 10)); TRAIL = float(os.environ.get('TRAIL', 0)); SW = os.environ.get('SW', '1') == '1'   # opposite engulfing + 3 on the other side of the line: close, flip
with contextlib.redirect_stdout(io.StringIO()):
    import simple_signs as ss
b = ss.b; o, h, l, c = (b[k].to_numpy() for k in ('open', 'high', 'low', 'close')); ix = b.index
T = ss.T.sort_values('t')
plays = [dict(x=int(r.x), t=int(r.t), z1=int(r.z1), L=float(r.L)) for _, r in T.iterrows()]
eq = 0.0; EQ = np.zeros(len(c)); tr = None; nwin = nloss = 0; free = 0
k0 = plays[0]['t']; k1 = min(len(c) - 1, max(p['z1'] for p in plays))
nsw = [0]
act = None   # the active play (latest confirmed zone)
pi = 0
for k in range(k0, k1 + 1):
    while pi < len(plays) and plays[pi]['t'] <= k: act = plays[pi]; act['first'] = True; pi += 1
    if tr:
        e, x, stp, best = tr
        best = max(best, h[k] if x == 1 else -l[k])
        if TRAIL and (best * x if x == 1 else -best) is not None:
            bp = best if x == 1 else -best
            if (bp - e) * x >= TRAIL: stp = max(stp, bp - TRAIL) if x == 1 else min(stp, bp + TRAIL)
        hitS = (l[k] <= stp) if x == 1 else (h[k] >= stp)
        hitT = (not TRAIL) and ((h[k] >= e + TP) if x == 1 else (l[k] <= e - TP))
        if hitS: pl = (stp - e) * x - 0.2; eq += pl; nwin += pl > 0; nloss += pl <= 0; tr = None
        elif hitT: eq += TP - 0.2; nwin += 1; tr = None
        else: tr = [e, x, stp, best]
    if SW and act and k <= act['z1'] and k > act['t']:
        x = act['x']; oth = (c[k] < act['L']) if x == 1 else (c[k] > act['L'])
        oeng = (c[k] < o[k] and h[k] >= h[k - 1] and l[k] <= l[k - 1]) if x == 1 else (c[k] > o[k] and h[k] >= h[k - 1] and l[k] <= l[k - 1])
        ocol = (lambda j: c[j] < o[j]) if x == 1 else (lambda j: c[j] > o[j])
        if oeng and oth: act['oe'] = k
        elif act.get('oe') is not None and k >= act['oe'] + 2 and ocol(k) and ocol(k - 1) and ocol(k - 2):
            if tr: pl = (c[k] - tr[0]) * tr[1] - 0.2; eq += pl; nwin += pl > 0; nloss += pl <= 0; tr = None
            act['x'] = -x; act['oe'] = None; act['first'] = True; act['t'] = k; nsw[0] += 1
    if tr is None and act and k <= act['z1']:
        x = act['x']; side_ok = (c[k] > act['L']) if x == 1 else (c[k] < act['L'])
        if act.get('first') and k == act['t']: go = True                      # the zone's confirm candle (3rd close)
        else: go = side_ok and k >= 1 and ((c[k - 1] < o[k - 1] and c[k] > o[k] and c[k] > h[k - 1]) if x == 1 else (c[k - 1] > o[k - 1] and c[k] < o[k] and c[k] < l[k - 1]))
        act['first'] = False
        if go: tr = [c[k], x, c[k] - SL * x, h[k] if x == 1 else -l[k]]
    EQ[k] = eq + (((l[k] if tr[1] == 1 else h[k]) - tr[0]) * tr[1] - 0.2 if tr else 0)
E_ = EQ[k0:k1 + 1]; dd = (np.maximum.accumulate(np.maximum(E_, 0)) - E_).max()
print(f"RAPID SL {SL} TP {TP} TRAIL {TRAIL} | end {eq:.0f} trades {nwin + nloss} win {100 * nwin / max(1, nwin + nloss):.0f}% drop ${dd:.0f} switches {nsw[0]}")
# 24 Dec results Dec/Oct/Nov/Mar at 0.01. No switch: SL8 TP15 +184/+280/-82/-540 = -158 (best). With switch (SW=1):
#   SL5 TP10 -873; SL5 TP15 -271; SL8 TP15 +125/+125/-129/+183 = +304 (drop $786); SL10 TP20 +194/+198/-143/+1223 = +1,472 (drop $791).
#   March = 1,800-3,000 trades (huge 5-minute candles), so it depends on cheap fills there.
import pandas as _pd
prev = 0.0
for me in _pd.date_range(ix[k0].normalize(), ix[k1], freq='ME'):
    kk = min(int(ix.searchsorted(me + _pd.Timedelta('23:59:00'), side='right')) - 1, k1)
    seg = EQ[max(k0, int(ix.searchsorted(me.replace(day=1)))):kk + 1]
    print(f"MONTH {me:%Y-%m} {EQ[kk] - prev:+.0f} trades_dd ${(np.maximum.accumulate(seg) - seg).max():.0f}"); prev = EQ[kk]
print(f"MONTH last {EQ[k1] - prev:+.0f}")
# CORRECTION 24 Dec: the month runs above ran to the END of the data (not the month end), so they were cumulative. One run from Jan,
#   SL10 TP20 + switch, per month: +93/-158/+347/-148/-219/+191/+205/-523/-29/+272/+388/Dec +127 = 2026 +$541, 2,292 trades
#   (~9/day), win 35%, biggest drop $823 (safe ~$1,235). 6 green / 6 red months.
# BACK TO THE ORIGINAL (owner 24 Dec): one trade per zone sign (simple_signs defaults), TP $10, no stop, no limits:
#   TP hit Dec 34/35 (97%), Nov 34/37 (92%), Oct 58/60 (97%), Mar 45/47 (96%). The misses never come back (held to 23 Dec):
#   Dec -19; Nov -362/-267/-40; Oct -609/-582; Mar -1,425/-1,390. Worst against before a TP: Dec $68, Nov $303, Oct $205, Mar $473.
