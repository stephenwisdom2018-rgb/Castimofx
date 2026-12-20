"""Owner idea (20 Dec 2026): the strong buy happens BELOW G, not above it.

After price comes down from F and sweeps E, the low is G. Save G (memory, no time limit
inside MAX_DAYS). Do not buy above G. Wait until price trades below G, then inside that
zone find a small high H (under G), a pullback I, and buy the moment a wick breaks H.
F is saved too: above F is where the sell happens (small low under... a small low above F,
pullback, break of that low = sell). Sell structures are the mirror.

Modes compared (accuracy first, owner: "we want the accuracy now"):
  OLD   = H and I above G, before price goes below G (the current way)
  G1    = first H-I-break under G
  G2    = under G, the pullback I must sweep a previous small low that is already under G
  F1/F2 = the same at F, in the opposite direction (sell above the F of a buy structure)
Stop = $1 past I (max $20). Outcome = which comes first, the target or the stop, within 1 day.

CASTIMO_FILES=data/XAUUSDb_M1_2025-12_2026-11.csv python research/zone_structure.py
"""
import os, sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
from castimofx import load_csv
from castimofx.sweep import find_signals, rsi, rsi_swings

KW = dict(tol=1.0, minor_e=5, structure='takeout', takeout_counts=True)
PIV = int(os.environ.get('PIV', 3))       # small pivot: candles each side
MAX_DAYS = int(os.environ.get('MAX_DAYS', 5))
SPREAD = 0.20
TARGETS = (10, 20, 30)


def pivots(h, l, k):
    """Small pivots keyed by the bar on which they are known (k candles after)."""
    ph, pl = {}, {}
    for i in range(k, len(h) - k):
        if h[i] == h[i - k:i + k + 1].max():
            ph[i + k] = (i, h[i])
        if l[i] == l[i - k:i + k + 1].min():
            pl[i + k] = (i, l[i])
    return ph, pl


def zones(df):
    """(created_bar, direction_of_trade, level, kind, g_bar) for every G and its F."""
    ev = []
    find_signals(df, **KW, g_events=ev)
    h, l, c = (df[k].to_numpy(float) for k in ('high', 'low', 'close'))
    sw = rsi_swings(h, l, rsi(c), 68, 32, True)
    out = []
    for d, _e, g, gi, conf in ev:
        fk = 'H' if d == 1 else 'L'
        prev = [s for s in sw if s.kind == fk and s.index < gi]
        if not prev:
            continue
        f = prev[-1].price
        out.append((conf, d, g, 'G', gi))      # buy below G (buy structure)
        out.append((conf, -d, f, 'F', gi))     # sell above F (buy structure)
    return out


def find_trade(t0, d, z, mode, h, l, ph, pl, end):
    """Return (bar, entry, stop) or None. d = trade direction, z = zone level."""
    hi_d, lo_d = (ph, pl) if d == 1 else (pl, ph)   # 'H' pivots and 'I' pivots seen from the trade side
    inside = lambda p: p < z if d == 1 else p > z
    entered = mode == 'OLD'
    H = I = None
    lows = []
    for t in range(t0, end):
        if mode == 'OLD':
            if (l[t] < z) if d == 1 else (h[t] > z):
                return None                     # price went past G first: old buy is void
        elif not entered:
            if (l[t] < z) if d == 1 else (h[t] > z):
                entered = True
            continue
        # trigger on this bar (levels known before it)
        if H is not None and I is not None and I[0] > H[0]:
            if (h[t] > H[1]) if d == 1 else (l[t] < H[1]):
                stop = I[1] - d * 1.0
                if abs(H[1] - stop) > 20:
                    stop = H[1] - d * 20
                return t, H[1], stop
        p = hi_d.get(t)
        if p is not None and p[0] >= t0:
            if mode == 'OLD' or inside(p[1]):
                H, I = p, None
        q = lo_d.get(t)
        if q is not None and q[0] >= t0 and H is not None and q[0] > H[0]:
            if mode in ('G2', 'F2'):
                swept = any((q[1] < x) if d == 1 else (q[1] > x) for x in lows)
                if swept:
                    I = q
            else:
                I = q
        if q is not None and q[0] >= t0 and mode != 'OLD' and inside(q[1]):
            lows.append(q[1])
    return None


def outcome(t, d, entry, stop, h, l, tp):
    e = entry + (SPREAD if d == 1 else 0)
    risk = abs(e - stop)
    tgt = e + d * tp
    for k in range(t, min(len(h), t + 1440)):
        if (l[k] <= stop) if d == 1 else (h[k] + SPREAD >= stop):
            return -risk
        if k > t and ((h[k] >= tgt) if d == 1 else (l[k] + SPREAD <= tgt)):
            return tp
    return None


def run(df):
    h, l = df['high'].to_numpy(float), df['low'].to_numpy(float)
    ph, pl = pivots(h, l, PIV)
    zs = zones(df)
    rows = []
    for conf, d, z, kind, gi in zs:
        modes = ('OLD', 'G1', 'G2') if kind == 'G' else ('F1', 'F2')
        end = min(len(df), conf + 1 + MAX_DAYS * 1440)
        for m in modes:
            tr = find_trade(conf + 1, d, z, m, h, l, ph, pl, end)
            if tr is None:
                rows.append(dict(mode=m, dir=d, found=0))
                continue
            t, entry, stop = tr
            r = dict(mode=m, dir=d, found=1, time=df.index[t], wait_h=(t - conf) / 60, risk=abs(entry - stop))
            for tp in TARGETS:
                r[f'tp{tp}'] = outcome(t, d, entry, stop, h, l, tp)
            rows.append(r)
    return pd.DataFrame(rows)


def report(res, label):
    print(f'\n=== {label} (pivot {PIV}, memory {MAX_DAYS} days) ===')
    print('mode  zones  trades  found%  wait_h  risk$ | ' + ' | '.join(f'TP${tp}: win%  $' for tp in TARGETS))
    for m in ('OLD', 'G1', 'G2', 'F1', 'F2'):
        x = res[res['mode'] == m]
        if x.empty:
            continue
        f = x[x.found == 1]
        line = f'{m:4} {len(x):6} {len(f):7} {100*len(f)/len(x):6.0f}% {f.wait_h.median():6.1f} {f.risk.mean():6.1f} |'
        for tp in TARGETS:
            v = f[f'tp{tp}'].dropna()
            line += f' {100*(v > 0).mean():5.0f}% {v.sum():+7.0f} |'
        print(line)


if __name__ == '__main__':
    files = os.environ.get('CASTIMO_FILES', 'data/XAUUSDb_M1_2025-12_2026-11.csv').split(',')
    for fp in files:
        df = load_csv(fp)
        res = run(df)
        if '2025-12_2026' in fp:
            res = res[(res.found == 0) | (res.time >= '2026-01-01')]
        report(res, fp)
        res.to_csv(f'/tmp/claude-0/s/377397500405/scratchpad/zone_{os.path.basename(fp)}', index=False)
