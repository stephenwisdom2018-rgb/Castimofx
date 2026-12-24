"""Owner 24 Dec: ONE trade at a time, no limits. Per zone: the first sign (simple_signs defaults) -> enter, TP $10, stop $10.
Then at most ONE more trade in that zone:
 - after a stop: whichever confirms first (engulfing + 3 candles): same direction -> TP doubled ($20), or the opposite (reversal:
   opposite engulfing touching/back across the line + 3) -> TP $10;
 - after a TP: only the reversal (opposite confirm across the line), TP $10.
Stop always $10. Zone over at the next structure. A new zone's sign while a trade is open is skipped."""
import os, sys, contextlib, io
import numpy as np, pandas as pd
sys.path[:0] = ['.', 'research', 'research/owner_m5']
SL = float(os.environ.get('SL', 10)); TP = float(os.environ.get('TP', 10)); TP2 = float(os.environ.get('TP2', 20))
with contextlib.redirect_stdout(io.StringIO()):
    import simple_signs as ss
b = ss.b; o, h, l, c = (b[k].to_numpy() for k in ('open', 'high', 'low', 'close')); ix = b.index
sig = {}
for _, r in ss.T.iterrows(): sig.setdefault(ix.get_loc(r.entry), (1 if r.side == 'BUY' else -1, int(r.z1), float(r.L)))
k0 = min(sig); eq = 0.0; EQ = np.zeros(len(c)); tr = None; Z = None; nw = nl = 0; LOG = []
def engx(k, x): return (c[k] > o[k] if x == 1 else c[k] < o[k]) and h[k] >= h[k - 1] and l[k] <= l[k - 1]
def col(k, x): return c[k] > o[k] if x == 1 else c[k] < o[k]
for k in range(k0, len(c)):
    if tr:
        e, x, tp, sl, kind = tr
        if (l[k] <= sl) if x == 1 else (h[k] >= sl):
            eq += -SL - 0.2; nl += 1; LOG.append((ix[k], kind, -SL)); tr = None
            if Z and Z['n'] == 1: Z['mode'] = 'after_stop'; Z['from'] = k; Z['eb'] = {1: None, -1: None}
        elif (h[k] >= tp) if x == 1 else (l[k] <= tp):
            eq += abs(tp - e) - 0.2; nw += 1; LOG.append((ix[k], kind, abs(tp - e))); tr = None
            if Z and Z['n'] == 1: Z['mode'] = 'after_tp'; Z['from'] = k; Z['eb'] = {1: None, -1: None}
    if tr is None and k in sig:
        x, z1, L = sig[k]; Z = dict(x=x, z1=z1, L=L, n=1, mode=None); tr = [c[k], x, c[k] + TP * x, c[k] - SL * x, 'first']
    elif tr is None and Z and Z['mode'] and k <= Z['z1'] and k > Z['from']:
        x0 = Z['x']; cand = [-x0] if Z['mode'] == 'after_tp' else [x0, -x0]
        for x in cand:
            if engx(k, x) and (x == x0 or ((l[k] <= Z['L']) if x == -1 else (h[k] >= Z['L']))): Z['eb'][x] = k
            elif Z['eb'][x] is not None and k >= Z['eb'][x] + 3 and col(k, x) and col(k - 1, x) and col(k - 2, x):
                if x != x0 and not ((c[k] < Z['L']) if x == -1 else (c[k] > Z['L'])): continue   # reversal must be across the line
                t_ = TP2 if x == x0 else TP
                tr = [c[k], x, c[k] + t_ * x, c[k] - SL * x, 'same x2' if x == x0 else 'reversal']; Z['n'] = 2; Z['mode'] = None; break
    EQ[k] = eq + ((((l[k] if tr[1] == 1 else h[k]) - tr[0]) * tr[1] - 0.2) if tr else 0)
E_ = EQ[k0:]; dd = (np.maximum.accumulate(np.maximum(E_, 0)) - E_).max()
first = [p for t, kd, p in LOG if kd == 'first']; sec = [p for t, kd, p in LOG if kd != 'first']
print(f"RES end {eq:+.0f} trades {nw + nl} win {100 * nw / max(1, nw + nl):.0f}% drop ${dd:.0f} | first {len(first)} won {sum(p > 0 for p in first)} | 2nd {len(sec)} won {sum(p > 0 for p in sec)}")
# 24 Dec results 2026 at 0.01: -62/-22/+107/-3/-145/+27/+16/+5/-5/-15/-91/+20 = -168, 820 trades, win ~47%, worst month drop $169.
#   First trades win 317/568 (56%) with the $10 stop (no stop: ~96% reach +$10); second trades 88/225 (39%).
