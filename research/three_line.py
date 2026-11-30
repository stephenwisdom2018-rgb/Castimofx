"""Owner's fresh idea (30 Nov 2026): 3 CANDLES ON A RSI SWING LINE.
Lines: every M5 RSI14 episode <= 32 gives a line at its lowest low, every episode >= hi gives a line at its highest high
(known when RSI leaves the zone). Lines live `life` days. BUY: on the TF chart, 3 green candles in a row, the first one
touches a line (low - tol <= line <= high + tol), and all 3 candles pass through the SMA 10 (low <= MA <= high).
SELL mirrors with 3 red candles. Any line (support or resistance: reversal or continuation).
Entry 'now': next TF bar open. Entry 'back': a limit at the line within `wait` TF bars ("price comes back to the swing").
Stop $1 beyond the lower of (pattern low, line) (min $5, cap $25), target rr x risk. One trade at a time.
Stops/targets on M1, stop first. 0.01, $0.10 commission."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.wonder as W

def lines_m5(m1, hi=70, lo=32, life_days=5):
    m5 = m1.resample('5min', label='left', closed='left').agg(dict(h='max', l='min', c='last')).dropna()
    r = W.rsi(m5.c.to_numpy()); H, L = m5.h.to_numpy(), m5.l.to_numpy(); t = m5.index + pd.Timedelta(minutes=5)
    out = []; st = 0; ext = None
    for i in range(20, len(r)):
        if st == 0:
            if r[i] <= lo: st, ext = -1, L[i]
            elif r[i] >= hi: st, ext = 1, H[i]
        elif st == -1:
            if r[i] <= lo: ext = min(ext, L[i])
            else: out.append((t[i], ext)); st = 0
        else:
            if r[i] >= hi: ext = max(ext, H[i])
            else: out.append((t[i], ext)); st = 0
    return out, pd.Timedelta(days=life_days)

def run(m1, S, E, tf=15, hi=70, tol=0.5, entry='now', wait=12, rr=3.0, cap=25.0, life_days=5, comm=0.10, sides=(1, -1), mamode='touch', first='touch', tgt='rr', minhits=1, hitd=2.0):
    LN, life = lines_m5(m1, hi=hi, life_days=life_days)
    b = m1.resample(f'{tf}min', label='left', closed='left').agg(dict(o='first', h='max', l='min', c='last', sp='first')).dropna()
    O, H, L, C, SP = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c', 'sp')); tb = b.index; n = len(O)
    M = pd.Series(C).rolling(10).mean().to_numpy()
    mh, ml, ms = m1['h'].to_numpy(), m1['l'].to_numpy(), m1['sp'].to_numpy(); mt = m1.index
    st1 = np.searchsorted(mt.values, tb.values); lt = np.array([x[0] for x in LN], dtype='datetime64[ns]'); lp = np.array([x[1] for x in LN])
    out = []; busy = -1
    for i in range(12, n - 1):
        a = i - 2                                                   # first candle of the 3
        if np.isnan(M[a]) or not (S <= str(tb[i + 1]) < E): continue
        known = (lt <= np.datetime64(tb[a])) & (lt > np.datetime64(tb[a] - life))
        if not known.any(): continue
        for d in sides:
            col = (C[a:i + 1] > O[a:i + 1]).all() if d == 1 else (C[a:i + 1] < O[a:i + 1]).all()
            if not col: continue
            if mamode == 'touch' and not all(L[j] <= M[j] <= H[j] for j in range(a, i + 1)): continue
            if mamode == 'side' and not all((C[j] - M[j]) * d > 0 for j in range(a, i + 1)): continue
            if mamode == 'any' and not (all((C[j] - M[j]) * d > 0 for j in range(a, i + 1)) or all(L[j] <= M[j] <= H[j] for j in range(a, i + 1))): continue
            if first == 'cross': touch = lp[known][((O[a] - lp[known]) * d < 0) & ((C[a] - lp[known]) * d > 0)]
            else: touch = lp[known][(L[a] - tol <= lp[known]) & (lp[known] <= H[a] + tol)]
            if minhits > 1 and len(touch):
                kp = lp[known]; touch = np.array([x for x in touch if (np.abs(kp - x) <= hitd).sum() >= minhits])
            if len(touch) == 0: continue
            line = touch.min() if d == 1 else touch.max()
            ext = min(L[a:i + 1].min(), line) if d == 1 else max(H[a:i + 1].max(), line)
            if entry == 'now':
                j0 = st1[i + 1]; e = O[i + 1] + (SP[i + 1] if d == 1 else 0)
            else:                                                   # limit at the line within `wait` bars
                lim = line + (0 if d == 1 else 0); j_end = st1[min(i + 1 + wait, n - 1)]; j0 = None
                for j in range(st1[i + 1], j_end):
                    if (d == 1 and ml[j] + ms[j] <= lim) or (d == -1 and mh[j] >= lim): j0 = j; break
                if j0 is None: continue
                e = lim
            if j0 <= busy: continue
            risk = max(abs(e - ext) + 1.0, 5.0)
            if risk > cap: continue
            stop, T = e - d * risk, e + d * rr * risk
            if tgt == 'line':
                nxt = lp[known][(lp[known] - e) * d > risk]
                if len(nxt): T = nxt.min() if d == 1 else nxt.max()
            hs = (ml[j0:] <= stop) if d == 1 else (mh[j0:] + ms[j0:] >= stop)
            ht = (mh[j0:] >= T) if d == 1 else (ml[j0:] + ms[j0:] <= T)
            ks = int(np.argmax(hs)) if hs.any() else 10**9; kt = int(np.argmax(ht)) if ht.any() else 10**9
            if ks == kt == 10**9: continue
            if ks <= kt: out.append((mt[j0], mt[j0 + ks], -risk - comm)); busy = j0 + ks
            else: out.append((mt[j0], mt[j0 + kt], abs(T - e) - comm)); busy = j0 + kt
    return [(pd.Timestamp(x), pd.Timestamp(y), float(p)) for x, y, p in out]

def signals(m1, S, E, tf, LN, life, mamode='any', first='cross', tol=1.0, nearest=True):
    """Signals only (no trade). nearest=True: the line must be the nearest known line below (support) or above
    (resistance) the close before the pattern, from memory (any age within `life`)."""
    b = m1.resample(f'{tf}min', label='left', closed='left').agg(dict(o='first', h='max', l='min', c='last', sp='first')).dropna()
    O, H, L, C, SP = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c', 'sp')); tb = b.index; n = len(O)
    M = pd.Series(C).rolling(10).mean().to_numpy(); mt = m1.index; st1 = np.searchsorted(mt.values, tb.values)
    lt = np.array([x[0] for x in LN], dtype='datetime64[ns]'); lp = np.array([x[1] for x in LN]); out = []
    for i in range(12, n - 1):
        a = i - 2
        if np.isnan(M[a]) or not (S <= str(tb[i + 1]) < E): continue
        kn = (lt <= np.datetime64(tb[a])) & (lt > np.datetime64(tb[a] - life))
        if not kn.any(): continue
        kp = lp[kn]; ref = C[a - 1]
        cand = []
        if nearest:
            below, above = kp[kp <= ref], kp[kp >= ref]
            if len(below): cand.append(below.max())
            if len(above): cand.append(above.min())
        else: cand = list(kp)
        for d in (1, -1):
            if not ((C[a:i + 1] > O[a:i + 1]).all() if d == 1 else (C[a:i + 1] < O[a:i + 1]).all()): continue
            side = all((C[j] - M[j]) * d > 0 for j in range(a, i + 1)); thru = all(L[j] <= M[j] <= H[j] for j in range(a, i + 1))
            if not (side or thru if mamode == 'any' else side if mamode == 'side' else thru if mamode == 'touch' else True): continue
            for x in cand:
                hit = ((O[a] - x) * d < 0 and (C[a] - x) * d > 0) if first == 'cross' else (L[a] - tol <= x <= H[a] + tol)
                if not hit: continue
                ext = min(L[a:i + 1].min(), x) if d == 1 else max(H[a:i + 1].max(), x)
                out.append((st1[i + 1], d, O[i + 1] + (SP[i + 1] if d == 1 else 0), ext, round(x, 2), tf)); break
    return out

def run_levels(m1, S, E, rule='first', life_days=60, rr=5.0, cap=25.0, comm=0.10, **kw):
    """M5 and M15 signals together, earliest first, one trade at a time. rule: 'first' = one trade per line (the first
    signal), 'both' = one trade per line per direction (the later opposite one too), 'all' = no line limit."""
    LN, life = lines_m5(m1, life_days=life_days)
    sig = sorted(signals(m1, S, E, 5, LN, life, **kw) + signals(m1, S, E, 15, LN, life, **kw), key=lambda x: x[0])
    mh, ml, ms = m1['h'].to_numpy(), m1['l'].to_numpy(), m1['sp'].to_numpy(); mt = m1.index
    used = {}; out = []; busy = -1; tags = []
    for j0, d, e, ext, line, tf in sig:
        if j0 <= busy: continue
        u = used.get(line, set())
        if rule == 'first' and u: continue
        if rule == 'both' and d in u: continue
        risk = max(abs(e - ext) + 1.0, 5.0)
        if risk > cap: continue
        stop, T = e - d * risk, e + d * rr * risk
        hs = (ml[j0:] <= stop) if d == 1 else (mh[j0:] + ms[j0:] >= stop)
        ht = (mh[j0:] >= T) if d == 1 else (ml[j0:] + ms[j0:] <= T)
        ks = int(np.argmax(hs)) if hs.any() else 10**9; kt = int(np.argmax(ht)) if ht.any() else 10**9
        if ks == kt == 10**9: continue
        p = -risk - comm if ks <= kt else rr * risk - comm; k = min(ks, kt)
        tags.append('opposite' if u and d not in u else ('repeat' if d in u else 'first'))
        used.setdefault(line, set()).add(d); out.append((pd.Timestamp(mt[j0]), pd.Timestamp(mt[j0 + k]), float(p))); busy = j0 + k
    run_levels.tags = tags
    return out
