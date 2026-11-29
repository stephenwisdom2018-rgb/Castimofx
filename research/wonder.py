"""Owner's MA+RSI WONDER EA v5.16 (29 Nov 2026) rebuilt in Python, fixed 0.01, 10 positions (max at $1,000+).
Direction: M5 RSI14 <= 30 -> BUY (stays until RSI >= 70) and the reverse. A flip closes the opposite basket.
Entry: M1 swings (pivot lows, lookback 2, higher by >= $1): 2 swings -> wait for a sweep of swing 2 (3rd swing locks,
must sweep swing 3) -> M1 READY; then M5: 3 soldiers (3 bull non-doji candles touching SMA10, close above) -> sweep of their
low -> close above the sweep low -> bull non-doji confirm (max 60 M5 bars) -> market buy + 9 buy limits $2 apart.
Refill: when the direction is armed (fresh RSI extreme, incl. the flip itself) and no basket is open, a full basket
opens at once at market (limits from the remembered zone). Exit: whole basket closes when bid >= first entry + $20, or
all closes at -$1,000 floating. No stop loss. News filter not modelled. Inside an M1 candle: fills and the loss check
first (worst case), then the target. Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.apostle as A

Y = sys.argv[1] if len(sys.argv) > 1 else '2026'
A.Y = Y
A.FILE = 'data/XAUUSDb_M1_2025-12_2026-11.csv' if Y == '2026' else 'data/XAUUSDb_M1_2025-01_2025-08.csv'
S, E = ('2026-01-01', '2026-11-26') if Y == '2026' else ('2025-02-01', '2025-08-01')
GAP, MOVE, NPOS, MAXLOSS = 2.0, 20.0, 10, 1000.0

def rsi(c, n=14):
    ch = np.diff(c, prepend=c[0]); g = A.wilder(np.maximum(ch, 0), n); l = A.wilder(np.maximum(-ch, 0), n)
    return 100 - 100 / (1 + g / np.maximum(l, 1e-9))

def run(m1=None, maxloss=MAXLOSS, npos=NPOS):
    m1 = A.load() if m1 is None else m1
    t1 = m1.index; o, h, l, c, sp = (m1[k].to_numpy() for k in ('o', 'h', 'l', 'c', 'sp')); n = len(o)
    m5 = m1.resample('5min', label='left', closed='left').agg(dict(o='first', h='max', l='min', c='last')).dropna()
    r5 = rsi(m5.c.to_numpy()); ma5 = pd.Series(m5.c.to_numpy()).rolling(10).mean().to_numpy()
    O5, H5, L5, C5 = (m5[k].to_numpy() for k in 'ohlc'); t5 = m5.index
    pos5 = np.searchsorted(t5.values, t1.values, side='right') - 1     # M5 bar containing each M1 bar
    bull = lambda k: C5[k] > O5[k]; bear = lambda k: C5[k] < O5[k]
    doji = lambda k: (H5[k] - L5[k]) <= 0 or abs(C5[k] - O5[k]) < 0.15 * (H5[k] - L5[k])
    D = 0; armed = {1: False, -1: False}; active = {1: False, -1: False}
    sw = {1: [None, None, None], -1: [None, None, None]}; m1st = {1: 0, -1: 0}       # 0 none 1 two 2 locked 3 ready
    m5st = {1: 0, -1: 0}; lvl = {1: 0.0, -1: 0.0}; swp = {1: 0.0, -1: 0.0}; age = {1: 0, -1: 0}
    zone = {1: 0.0, -1: 0.0}; first = {1: 0.0, -1: 0.0}
    opn = {1: [], -1: []}; pend = {1: [], -1: []}; out = []; worst = 0.0; closed = 0.0; sigs = []
    def close_side(d, i, px):
        nonlocal closed
        for (t0, e) in opn[d]:
            p = (px - e) * d; out.append((t0, t1[i], p)); closed += p
        opn[d] = []; pend[d] = []; first[d] = 0.0
    def reset_m1(d): sw[d] = [None, None, None]; m1st[d] = 0
    def basket(d, base, i):
        close_side(-d, i, o[i] if d == 1 else o[i] + sp[i]);
        if not opn[d]:
            e = o[i] + sp[i] if d == 1 else o[i]; opn[d].append((t1[i], e)); first[d] = e
        zone[d] = base
        now = o[i] + sp[i] if d == 1 else o[i]                     # MT5 rejects a limit on the wrong side of price
        pend[d] = [q for q in (base - d * GAP * k for k in range(1, npos)) if (q < now if d == 1 else q > now)]
    last5 = -1
    for i in range(30, n - 1):
        new5 = pos5[i] != last5
        if new5:
            last5 = pos5[i]; k = pos5[i] - 1                       # last closed M5 bar
            if k >= 20 and not np.isnan(r5[k]):
                if r5[k] <= 30:
                    if D != 1:
                        close_side(-1, i, o[i] + sp[i]); zone[-1] = 0.0; active[-1] = False; armed[-1] = False
                        reset_m1(-1); m5st[-1] = 0; age[-1] = 0
                        D = 1; active[1] = True; armed[1] = True; reset_m1(1); m5st[1] = 0; age[1] = 0
                    else:
                        if r5[k - 1] > 30: armed[1] = True
                        active[1] = True
                elif r5[k] >= 70:
                    if D != -1:
                        close_side(1, i, o[i]); zone[1] = 0.0; active[1] = False; armed[1] = False
                        reset_m1(1); m5st[1] = 0; age[1] = 0
                        D = -1; active[-1] = True; armed[-1] = True; reset_m1(-1); m5st[-1] = 0; age[-1] = 0
                    else:
                        if r5[k - 1] < 70: armed[-1] = True
                        active[-1] = True
        # M1 structure on the bar 3 back (pivot, lookback 2) and sweep on the last closed bar
        if D != 0 and i >= 6:
            s = i - 3; d = D
            piv = (l[s] < l[s - 1] and l[s] < l[s - 2] and l[s] < l[s + 1] and l[s] < l[s + 2]) if d == 1 else \
                  (h[s] > h[s - 1] and h[s] > h[s - 2] and h[s] > h[s + 1] and h[s] > h[s + 2])
            if piv:
                v = l[s] if d == 1 else h[s]; W = sw[d]
                if W[0] is None: W[0] = v
                elif W[1] is None:
                    if (v - W[0]) * d >= 1.0: W[1] = v; m1st[d] = 1
                elif W[2] is None:
                    if (v - W[1]) * d >= 1.0: W[2] = v; m1st[d] = 2
            ext = l[i - 1] if d == 1 else h[i - 1]
            if m1st[d] == 1 and (ext - sw[d][1]) * d < 0: m1st[d] = 3
            if m1st[d] == 2 and (ext - sw[d][2]) * d < 0: m1st[d] = 3
        if new5 and D != 0:
            d = D; k = pos5[i] - 1
            if m1st[d] == 3 and k >= 13:
                fire = False
                if m5st[d] == 0:
                    ok = all((bull(j) if d == 1 else bear(j)) and not doji(j) and L5[j] <= ma5[j] <= H5[j]
                             and ((C5[j] >= ma5[j]) if d == 1 else (C5[j] <= ma5[j])) for j in (k, k - 1, k - 2))
                    if ok: lvl[d] = min(L5[k - 2:k + 1]) if d == 1 else max(H5[k - 2:k + 1]); m5st[d] = 1; age[d] = 0
                else:
                    age[d] += 1
                    if age[d] > 60: m5st[d] = 0; age[d] = 0
                    elif m5st[d] == 1:
                        ext = L5[k] if d == 1 else H5[k]
                        if (ext - lvl[d]) * d < 0: swp[d] = ext; m5st[d] = 2
                    elif m5st[d] == 2:
                        if (C5[k] - swp[d]) * d > 0: m5st[d] = 3
                    elif m5st[d] == 3:
                        if (bull(k) if d == 1 else bear(k)) and not doji(k): m5st[d] = 0; age[d] = 0; fire = True
                if fire and S <= str(t1[i]) < E: sigs.append((i, d, swp[d]))
                if fire and not opn[d] and not pend[d] and S <= str(t1[i]) < E:
                    base = o[i] + sp[i] if d == 1 else o[i]; basket(d, base, i); armed[d] = False
            if active[d] and armed[d] and not opn[d] and not pend[d] and S <= str(t1[i]) < E:
                base = zone[d] if zone[d] > 0 else (o[i] + sp[i] if d == 1 else o[i]); zone[d] = base
                basket(d, base, i); armed[d] = False
        # inside the candle: fills, loss check at the worst price, then the basket target
        for d in (1, -1):
            if pend[d]:
                ask_lo = l[i] + sp[i]; bid_hi = h[i]
                hit = [p for p in pend[d] if (ask_lo <= p if d == 1 else bid_hi >= p)]
                for p in hit: opn[d].append((t1[i], p))
                pend[d] = [p for p in pend[d] if p not in hit]
        fl = sum((l[i] - e) for _, e in opn[1]) + sum((e - h[i] - sp[i]) for _, e in opn[-1])
        worst = min(worst, fl)
        if fl <= -maxloss:
            # close at the price where the loss reaches the limit (approx: the candle extreme)
            close_side(1, i, l[i]); close_side(-1, i, h[i] + sp[i]); continue
        if opn[1] and first[1] > 0 and h[i] >= first[1] + MOVE: close_side(1, i, first[1] + MOVE)
        if opn[-1] and first[-1] > 0 and l[i] + sp[i] <= first[-1] - MOVE: close_side(-1, i, first[-1] - MOVE)
    run.sigs = sigs
    return sorted((pd.Timestamp(a), pd.Timestamp(b), float(p)) for a, b, p in out if S <= str(a) < E), worst

def single(m1, sigs, rr=2.0, tgt=None, minrisk=5.0):
    """WONDER improved: ONE trade per confirm signal (no grid), stop $1 beyond the sweep extreme (min $5),
    target rr x risk (or a fixed $tgt). One trade at a time."""
    t1 = m1.index; o, h, l, sp = (m1[k].to_numpy() for k in ('o', 'h', 'l', 'sp')); n = len(o); out = []; busy = -1
    for i, d, sw in sigs:
        if i <= busy: continue
        e = o[i] + sp[i] if d == 1 else o[i]
        risk = max(abs(e - sw) + 1, minrisk); st = e - d * risk; tp = e + d * (tgt if tgt else rr * risk)
        for w in range(i, n):
            if (l[w] <= st) if d == 1 else (h[w] + sp[w] >= st): out.append((t1[i], t1[w], -risk)); busy = w; break
            if (h[w] >= tp) if d == 1 else (l[w] + sp[w] <= tp): out.append((t1[i], t1[w], abs(tp - e))); busy = w; break
    return sorted((pd.Timestamp(a), pd.Timestamp(b), float(p)) for a, b, p in out)

if __name__ == '__main__':
    m1 = A.load()
    for ml in (1000, 300, 150):
        X, worst = run(m1, maxloss=ml)
        s = A.stats(X); print(Y, f'WONDER maxloss {ml}', s, 'worst floating', round(worst), flush=True)
