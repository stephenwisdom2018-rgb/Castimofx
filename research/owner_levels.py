"""Owner's level strategy (rules in research/OWNER_LEVELS_NOTES.md, 30 Nov 2026). No stop / take profit yet.
LINES (M5 only): RSI14 <= 32 starts a low swing -> line = lowest low until RSI >= 68 (the hook; line ready, a high swing
starts); RSI >= 68 starts a high swing -> line = highest high until RSI <= 32. A new line removes older lines within
$`near` of it (the most recent line is used). Lines are kept `days` days.
SIGNAL at a visit (price touches the line; a new visit only after the M5 RSI reached 68 or 32 since the last one): 3 same-colour candles, the 1st touches BOTH the MA10 and
the line; BUY candles through/above the MA, SELL through/below. M5 first; M15 only if M5 gave nothing in the visit window.
Entry = close of the 3rd candle.
TRADES: one direction at a time; a same-direction signal continues; a valid opposite signal closes and reverses."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.wonder as W

def bars(m1, tf):
    b = m1.resample(f'{tf}min', label='left', closed='left').agg(dict(o='first', h='max', l='min', c='last')).dropna()
    b['ma'] = b.c.rolling(10).mean(); return b

def make_lines(b5, near=10.0):
    r = W.rsi(b5.c.to_numpy()); H, L = b5.h.to_numpy(), b5.l.to_numpy(); t = b5.index
    out = []; st = 0; ext = et = None
    for i in range(20, len(r)):
        if st == 0:
            if r[i] <= 32: st, ext, et = -1, L[i], t[i]
            elif r[i] >= 68: st, ext, et = 1, H[i], t[i]
            continue
        if st == -1:
            if L[i] < ext: ext, et = L[i], t[i]
            if r[i] >= 68: out.append(('low', ext, et, t[i] + pd.Timedelta(minutes=5))); st, ext, et = 1, H[i], t[i]
        else:
            if H[i] > ext: ext, et = H[i], t[i]
            if r[i] <= 32: out.append(('high', ext, et, t[i] + pd.Timedelta(minutes=5))); st, ext, et = -1, L[i], t[i]
    return out

def active_lines(lines, at, near=10.0, days=60):
    """lines ready at time `at`, newest wins inside +-near; lines BETWEEN the most recent swing high and the most
    recent swing low are forgotten (owner, 30 Nov); lines outside that range stay (points of interest)."""
    live = [x for x in lines if x[3] <= at and x[3] > at - pd.Timedelta(days=days)]
    hi = max((x for x in live if x[0] == 'high'), key=lambda x: x[3], default=None)
    lo = max((x for x in live if x[0] == 'low'), key=lambda x: x[3], default=None)
    if hi is not None and lo is not None:
        top, bot = max(hi[1], lo[1]), min(hi[1], lo[1])
        live = [x for x in live if x is hi or x is lo or not (bot < x[1] < top)]
    live.sort(key=lambda x: x[3], reverse=True); keep = []
    for x in live:
        if all(abs(x[1] - y[1]) > near for y in keep): keep.append(x)
    return keep

def signal(B, line, t0, t1):
    for tf in (5, 15):                                   # M5 first; M15 only if M5 gave nothing
        b = B[tf].loc[t0 - pd.Timedelta(minutes=tf):t1]
        o, h, l, c, m = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c', 'ma')); ix = b.index
        for a in range(len(b) - 2):
            if ix[a] + pd.Timedelta(minutes=tf) <= t0 - pd.Timedelta(minutes=tf): continue
            if np.isnan(m[a]) or not (l[a] <= m[a] <= h[a] and l[a] <= line <= h[a]): continue
            for d in (1, -1):
                if not all((c[j] - o[j]) * d > 0 for j in range(a, a + 3)): continue
                ok = all((l[j] <= m[j] <= h[j]) or ((l[j] > m[j]) if d == 1 else (h[j] < m[j])) for j in range(a, a + 3))
                if ok: return (ix[a + 2] + pd.Timedelta(minutes=tf), tf, d, c[a + 2], ix[a])
    return None

def run(m1, S, E, near=10.0, days=60, window_h=3, visit='away5'):
    B = {5: bars(m1, 5), 15: bars(m1, 15)}; b5 = B[5]; lines = make_lines(b5, near)
    S, E = pd.Timestamp(S), pd.Timestamp(E); sigs = []
    rsi = pd.Series(W.rsi(b5.c.to_numpy()), index=b5.index)
    seg = b5.loc[S:E]; armed = {}
    for tt, row in seg.iterrows():
        r = rsi.loc[tt]
        for kind, p, et, ready in active_lines(lines, tt, near, days):
            key = (round(p, 2), et)
            touch = row.l <= p <= row.h
            if visit == 'away5':                            # run 5 way: a new visit after price was >= $5 away
                if key not in armed: armed[key] = [False, True]
                st = armed[key]
                if not st[0]:
                    st[0] = row.l > p + 5 or row.h < p - 5; st[1] = True
                    continue
            else:                                           # rule 14 way: RSI finished a swing AND price left the line
                if key not in armed: armed[key] = [True, True]
                st = armed[key]
                if not (st[0] and st[1]):
                    if r >= 68 or r <= 32: st[0] = True
                    if not touch: st[1] = True
                    continue
            if touch:
                armed[key] = [False, False]                 # rule 13: one visit = one (first) signal
                s = signal(B, p, tt, tt + pd.Timedelta(hours=window_h))
                if s: sigs.append(dict(time=s[0], tf=s[1], side='BUY' if s[2] == 1 else 'SELL', d=s[2], entry=round(s[3], 2),
                                       line=round(p, 2), line_type=kind, line_made=et, first=s[4]))
    sigs = sorted({(x['time'], x['d']): x for x in sigs}.values(), key=lambda x: x['time'])
    return sigs

def trades(m1, sigs):
    """one direction at a time: same side continues, opposite side reverses. P&L in $ at 0.01 (price move)."""
    out = []; cur = None
    for s in sigs:
        if cur is None: cur = s; continue
        if s['d'] == cur['d']: continue
        out.append(dict(open=cur['time'], side=cur['side'], entry=cur['entry'], close=s['time'], exit=s['entry'],
                        pnl=round((s['entry'] - cur['entry']) * cur['d'], 2)))
        cur = s
    return out, cur
