"""Owner 24 Dec: original zone signs (simple_signs defaults), TP $10, stop $10. After a stop, look for the same direction again,
entry only BELOW the first entry (buy; above for a sell): TRIG=eng (engulfing then 3 candles our way) or TRIG=any (any 3 candles).
After a stop the TP is TPR ($10 same or $20 doubled), stop stays $10. Keep re-entering until a win, the zone end or the next zone sign.
One trade at a time. Prints the result per month of one continuous run."""
import os, sys, contextlib, io
import numpy as np, pandas as pd
sys.path[:0] = ['.', 'research', 'research/owner_m5']
TRIG = os.environ.get('TRIG', 'any'); TPR = float(os.environ.get('TPR', 10)); SL = float(os.environ.get('SL', 10)); TP = 10.0
with contextlib.redirect_stdout(io.StringIO()):
    import simple_signs as ss
b = ss.b; o, h, l, c = (b[k].to_numpy() for k in ('open', 'high', 'low', 'close')); ix = b.index
sig = {}
for _, r in ss.T.iterrows(): sig.setdefault(ix.get_loc(r.entry), (1 if r.side == 'BUY' else -1, int(r.z1)))
ks = sorted(sig); k0, k1 = ks[0], len(c) - 1
eq = 0.0; EQ = np.zeros(len(c)); tr = None; seq = None; nw = nl = 0
for k in range(k0, k1 + 1):
    if tr:
        e, x, tp, sl = tr
        if (l[k] <= sl) if x == 1 else (h[k] >= sl):
            eq += -SL - 0.2; nl += 1; tr = None; seq['state'] = 'wait'; seq['from'] = k
        elif (h[k] >= tp) if x == 1 else (l[k] <= tp):
            eq += (tp - e) * x - 0.2; nw += 1; tr = None; seq = None
    if tr is None and k in sig:
        x, z1 = sig[k]; tr = [c[k], x, c[k] + TP * x, c[k] - SL * x]; seq = dict(x=x, E1=c[k], z1=z1, state='in', eb=None)
    elif tr is None and seq and seq['state'] == 'wait':
        x = seq['x']
        if k > seq['z1']: seq = None
        else:
            up = (lambda j: c[j] > o[j]) if x == 1 else (lambda j: c[j] < o[j])
            eng = up(k) and h[k] >= h[k - 1] and l[k] <= l[k - 1]
            below = (c[k] < seq['E1']) if x == 1 else (c[k] > seq['E1'])
            go = False
            if TRIG == 'any': go = k >= seq['from'] + 3 and up(k) and up(k - 1) and up(k - 2) and below
            else:
                if eng and k > seq['from']: seq['eb'] = k
                elif seq['eb'] is not None and k >= seq['eb'] + 3 and up(k) and up(k - 1) and up(k - 2) and below: go = True
            if go: tr = [c[k], x, c[k] + TPR * x, c[k] - SL * x]; seq['state'] = 'in'; seq['eb'] = None
    EQ[k] = eq + ((((l[k] if tr[1] == 1 else h[k]) - tr[0]) * tr[1] - 0.2) if tr else 0)
E_ = EQ[k0:]; dd = (np.maximum.accumulate(np.maximum(E_, 0)) - E_).max()
prev = 0.0; out = []
for me in pd.date_range(ix[k0].normalize(), ix[-1], freq='ME'):
    kk = int(ix.searchsorted(me + pd.Timedelta('23:59:00'), side='right')) - 1; out.append(f"{me:%b} {EQ[kk] - prev:+.0f}"); prev = EQ[kk]
out.append(f"Dec {EQ[-1] - prev:+.0f}")
print(f"TRIG {TRIG} TPR {TPR:.0f} | year {eq:+.0f} trades {nw + nl} win {100 * nw / max(1, nw + nl):.0f}% drop ${dd:.0f} | " + ' '.join(out))
# 24 Dec results 2026 Jan-Dec at 0.01 (each month's signs): any 3 + same TP -239; any 3 + TP x2 -22 (best, 5 green months, Nov -226);
#   engulfing+3 + same TP -317; engulfing+3 + TP x2 -160. Win 30-66%: with a $10 stop about half the trades are stopped first.
