"""Owner 5-minute drawing 1 (23 Dec 2026, research/owner_m5/reading1.png), confirmed:
 1 high (most recent swing high), 2 low (most recent swing low after it), 3 price breaks ABOVE the high,
 4 makes a new higher high, 5 falls and breaks BELOW the low. Mirror = low, high, break below the low, lower low,
 break above the high.
 Swings = M5 pivots (PIV bars each side). 'Most recent': the high is the last pivot high before the low, and the low
 is still the last pivot low when price finally breaks it (no newer pivot low in between, no newer
 pivot high before the high is broken). Break = wick through the line. The break of the low must
 come within MAXW M5 bars of the break of the high.
 PICTURES ONLY (no trades yet). M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_m5/structure1.py 2026-12 [draw N]"""
import sys, os
sys.path.insert(0, '.'); sys.path.insert(0, 'research')
import numpy as np, pandas as pd
from owner_ae15 import load

PIV, MAXW = int(os.environ.get('PIV', 5)), 288


def m5(df):
    return df.resample('5min').agg({'open': 'first', 'high': 'max', 'low': 'min', 'close': 'last'}).dropna()


def pivots(h, l, n):
    W = 2 * n + 1
    hw = np.lib.stride_tricks.sliding_window_view(h, W); lw = np.lib.stride_tricks.sliding_window_view(l, W)
    ph = np.zeros(len(h), bool); pl = np.zeros(len(h), bool)
    ph[n:len(h) - n] = hw.argmax(1) == n; pl[n:len(h) - n] = lw.argmin(1) == n
    return np.nonzero(ph)[0], np.nonzero(pl)[0]


def find(b, month, n=PIV):
    h, l = b.high.to_numpy(), b.low.to_numpy(); ix = b.index
    PH, PL = pivots(h, l, n); out = []
    for d in (1, -1):                                     # d=1: owner's drawing (break up, then down)
        Hs, Ls = (PH, PL) if d == 1 else (PL, PH)
        hi, lo = (h, l) if d == 1 else (-l, -h)          # "space" where the drawing is the right way up
        for j in Ls:                                      # the low (2)
            prevH = Hs[Hs < j]
            if not len(prevH): continue
            i = prevH[-1]; H1, L = hi[i], lo[j]           # the high (1) = most recent high before the low
            t = j + n                                     # low known
            nextL = Ls[Ls > j]
            brk = None
            for k in range(t, min(len(h), t + MAXW)):
                if lo[k] < L: break                       # low broken first: not the picture
                if hi[k] > H1: brk = k; break
            if brk is None: continue
            if len(nextL) and nextL[0] + n <= brk: continue   # a newer low appeared first: L is not the most recent
            top, ti, done = hi[brk], brk, None
            for k in range(brk, min(len(h), brk + MAXW)):
                if hi[k] > top: top, ti = hi[k], k
                if lo[k] < L: done = k; break
            if done is None: continue
            if len(nextL) and nextL[0] < done: continue            # a newer low formed: L is no longer the most recent low
            if ((Hs > j) & (Hs < brk)).any(): continue            # a newer high formed before the break of the high
            if ix[done].strftime('%Y-%m') != month: continue
            out.append(dict(d=d, hi1=(i, d * H1), low=(j, d * L), brk=brk, top=(ti, d * top), done=done))
    out.sort(key=lambda s: s['done']); return out


def draw(b, s, path):
    ix = b.index; i0 = max(0, s['hi1'][0] - 15); i1 = min(len(b) - 1, s['done'] + 15); d = b.iloc[i0:i1 + 1]; n = len(d)
    W, H, p = 1100, 520, 55; hi, lo = d.high.max() + 1, d.low.min() - 1
    X = lambda i: p + (i - i0 + 0.5) * (W - 2 * p) / n; Y = lambda v: 45 + (hi - v) * (H - 90) / (hi - lo); bw = max(2, (W - 2 * p) / n * 0.6)
    sv = [f'<rect width="100%" height="100%" fill="#fff"/>']
    for k, (t, r) in enumerate(d.iterrows()):
        i = i0 + k; col = '#1a7f37' if r.close >= r.open else '#c22'
        sv.append(f'<line x1="{X(i):.1f}" y1="{Y(r.high):.1f}" x2="{X(i):.1f}" y2="{Y(r.low):.1f}" stroke="{col}"/>'
                  f'<rect x="{X(i)-bw/2:.1f}" y="{Y(max(r.open, r.close)):.1f}" width="{bw:.1f}" height="{max(1, Y(min(r.open, r.close)) - Y(max(r.open, r.close))):.1f}" fill="{col}"/>')
        if t.minute == 0 and t.hour % 2 == 0: sv.append(f'<text x="{X(i):.1f}" y="{H-8}" font-size="11" fill="#777">{t:%H:%M}</text>')
    up = s['d'] == 1
    for (i, v), txt, col, top in ((s['hi1'], '1 high' if up else '1 low', '#c22' if up else '#22c', up),
                                  (s['low'], '2 low' if up else '2 high', '#22c' if up else '#c22', not up),
                                  (s['top'], '4 higher high' if up else '4 lower low', '#c22' if up else '#22c', up)):
        sv.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="5" fill="{col}"/><text x="{X(i)-20:.1f}" y="{Y(v)+(-10 if top else 22):.1f}" font-size="14" font-weight="bold" fill="{col}">{txt} {v:.2f}</text>')
    for (i, v), col in ((s['hi1'], '#c22' if up else '#22c'), (s['low'], '#22c' if up else '#c22')):
        sv.append(f'<line x1="{X(i):.1f}" y1="{Y(v):.1f}" x2="{W-p}" y2="{Y(v):.1f}" stroke="{col}" stroke-width="1.5" stroke-dasharray="6,4"/>')
    for k, txt in ((s['brk'], '3 break'), (s['done'], '5 break')):
        v = s['hi1'][1] if txt == '3 break' else s['low'][1]
        sv.append(f'<circle cx="{X(k):.1f}" cy="{Y(v):.1f}" r="7" fill="none" stroke="#000" stroke-width="2"/>'
                  f'<text x="{X(k)+9:.1f}" y="{Y(v)+(18 if (txt == "3 break") == up else -10):.1f}" font-size="13" font-weight="bold">{txt}</text>')
    title = f'{"Picture" if up else "Mirror picture"}: {ix[s["hi1"][0]]:%a %d %b %Y %H:%M} to {ix[s["done"]]:%H:%M} (server), 5-minute'
    sv.append(f'<text x="{p}" y="26" font-size="17" font-weight="bold">{title}</text>')
    open(path, 'w').write(f'<html><body style="margin:0"><svg width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg" font-family="Arial">' + ''.join(sv) + '</svg></body></html>')


if __name__ == '__main__':
    month = sys.argv[1] if len(sys.argv) > 1 else '2026-12'
    b = m5(load()); S = find(b, month); ix = b.index
    print(f'{month} PIV {PIV}: {len(S)} structures ({sum(s["d"] == 1 for s in S)} like the drawing, {sum(s["d"] == -1 for s in S)} mirror)')
    for k, s in enumerate(S, 1):
        print(k, 'drawing' if s['d'] == 1 else 'mirror ', ix[s['hi1'][0]].strftime('%a %d %b %H:%M'), '| 1', round(s['hi1'][1], 2), '| 2', round(s['low'][1], 2),
              '| 4', round(s['top'][1], 2), '| 5 break', ix[s['done']].strftime('%d %b %H:%M'))
    if 'draw' in sys.argv:
        N = int(sys.argv[sys.argv.index('draw') + 1])
        for k, s in enumerate(S[:N], 1): draw(b, s, f'research/owner_m5/pic_{month}_{k}.html')
