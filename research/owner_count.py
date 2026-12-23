"""Owner's count rule (23 Dec 2026, walk-through of 15-16 Dec), 1-minute. BUY (sell = mirror):
 Swing points = RSI-14 hooks (high: RSI reached 68+, low: RSI reached 32-; 1 Dec low 3710.85 had RSI 30.2 and the
 owner counted it). A low only exists once a high came after it.
 COUNT: start at a high A. The most recent low must be CUT by price (price goes below it) -> count +1.
   The lows keep falling: a higher low does not replace the low that is waiting to be cut.
   The highs must follow one another (each lower): if price sweeps the most recent high (even a wick) before the
   count is 3 -> the count starts again and that new top becomes A. Below level 3 anything may happen.
   3 cuts = count over: level 3 = the third low that was cut. The zone below level 3 STAYS. Then the count starts again
   (A = the next high).
 FORMATION in the zone (any time later): a low, a high below level 3, a HIGHER low (RSI hook at 30 again, above the low),
   then a 1-minute candle CLOSES above that high -> BUY. If price goes below the low first: no trade.
 Owner example: A 3727, 1 3711, B 3723, 2 3686, C 3704, 3 3671 (count over) ... low 3613, high 3630, higher low 3615,
 buy on the cut of 3630 (16 Dec ~20:45-20:51). VALIDITY ONLY (no money yet).
M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_count.py 2026-11 [draw N]"""
import sys
sys.path.insert(0, '.'); sys.path.insert(0, 'research')
import numpy as np, pandas as pd
import picture_fresh as pf
from owner_ae15 import load
pf.HI, pf.LO = 68.0, 32.0
KEEP = False   # True = a zone is never used up (every formation inside it is a trade)
MAXAGE = None  # zone lifetime in minutes (None = forever)
OPPEND = False # True = a new zone on the other side ends the open zones
OUTCOME = None # owner 23 Dec: f(setup) -> (exit minute, won). After a WINNING trade the zone's line moves to that
               # trade's formation low (buy) / high (sell): the next trade from the zone must form below it.


def cut_time(arr, t0, level):
    """first minute >= t0 where arr < level (arr already in buy space: lows, or -highs for sells)"""
    idx = np.nonzero(arr[t0:] < level)[0]
    return t0 + idx[0] if len(idx) else None


def zones_for(sw, lo_arr, hi_arr, d):
    """count state machine on the swing list for one side; returns zones (level, time, points).
    Owner: the highs while counting must follow one another; if price sweeps the recent high (even a wick),
    the count starts again and that new top becomes A."""
    Hk, Lk = ('H', 'L') if d == 1 else ('L', 'H')
    A = last_hi = pend = None; hb = 0; cnt = 0; pts = []; out = []
    for s in sw:
        v = d * s[1]
        if A is not None and s[2] > hb:
            seg = hi_arr[hb + 1:s[2] + 1]; j = int(np.argmax(seg))
            if seg[j] > last_hi:                                          # recent high swept -> start again
                b = hb + 1 + j; A = last_hi = seg[j]; hb = b; pend = None; cnt = 0
                pts = [('A', (Hk, d * seg[j], b, b))]
        if s[0] == Hk:
            if A is not None and s[2] == hb: continue
            if A is None or v > last_hi:
                A = last_hi = v; hb = s[2]; pend = None; cnt = 0; pts = [('A', s)]   # count starts again
            else:
                last_hi = v; hb = s[2]; pts.append(('hi', s))
        elif A is not None:
            if pend is not None and v < pend[0]:                         # the pending low was cut
                cnt += 1; pts.append((str(cnt), pend[1]))
                if cnt == 3:
                    t = cut_time(lo_arr, pend[1][3], pend[0])
                    out.append(dict(d=d, lvl=pend[0], t=t if t is not None else s[3], pts=list(pts)))
                    A = None; pend = None; cnt = 0; pts = []
                    continue
                pend = (v, s)
            elif pend is None or v < pend[0]:
                pend = (v, s)                                            # a higher low does not replace it: lows keep falling
    return out


def find(df, month):
    h, l, c = (df[k].to_numpy(float) for k in ('high', 'low', 'close'))
    sw = pf.swings(h, l, pf.rsi(c)); ix = df.index
    Z = zones_for(sw, l, h, 1) + zones_for(sw, -h, -l, -1)
    Z.sort(key=lambda z: z['t']); live = []; zi = 0; out = []
    for k in range(2, len(sw)):
        Hs, La = sw[k - 1], sw[k - 2]
        while zi < len(Z) and Z[zi]['t'] <= La[3]:
            if OPPEND: live = [z for z in live if z['d'] == Z[zi]['d']]
            live.append(Z[zi]); zi += 1
        if MAXAGE is not None: live = [z for z in live if Hs[3] - z['t'] <= MAXAGE]
        d = 1 if Hs[0] == 'H' else -1
        a, H = d * La[1], d * Hs[1]
        for z in live:
            while z.get('move') and z['move'][0][0] <= Hs[3]:
                z['lvl'] = min(z['lvl'], z['move'].pop(0)[1])
        zs = [z for z in live if z['d'] == d and H < z['lvl'] and a < z['lvl']]
        if not zs: continue
        t0 = Hs[3]
        t1 = sw[k + 1][3] if k + 1 < len(sw) else len(h)
        lo5 = d * (l[Hs[2]:t0 + 1].min() if d == 1 else h[Hs[2]:t0 + 1].max())
        if lo5 <= a: continue
        for t in range(t0 + 1, min(t1 + 1, len(h))):
            lo = d * l[t] if d == 1 else -h[t]
            if lo <= a: break
            lo5 = min(lo5, lo)
            if d * c[t] > H:
                z = max(zs, key=lambda z: z['t'])
                rec = dict(d=d, z=z, lvl=d * z['lvl'], a=(La[2], La[1]), H=(Hs[2], Hs[1]), five=d * lo5, buy=(t, c[t]))
                if ix[t].strftime('%Y-%m') in ((month,) if isinstance(month, str) else month): out.append(rec)
                if OUTCOME is not None:
                    te, won = OUTCOME(rec)
                    if won:                                               # every open zone of this side moves below it
                        for zz in live:
                            if zz['d'] == d: zz.setdefault('move', []).append((te, a)); zz['move'].sort()
                if not KEEP: live.remove(z)
                break
    return out, Z


def draw(df, s, path):
    ix = df.index; z = s['z']; up = s['d'] == 1
    i0 = max(0, z['pts'][0][1][2] - 30); i1 = min(len(df) - 1, s['buy'][0] + 40)
    if i1 - i0 > 3000: i0 = s['a'][0] - 400
    h, l = df.high.to_numpy()[i0:i1], df.low.to_numpy()[i0:i1]; n = i1 - i0
    W, H_, pad = 1300, 560, 55; ymax, ymin = h.max() + 2, l.min() - 2
    X = lambda i: pad + (i - i0) * (W - 2 * pad) / n; Y = lambda p: 40 + (ymax - p) * (H_ - 80) / (ymax - ymin)
    sv = [f'<line x1="{X(i0+j):.1f}" y1="{Y(h[j]):.1f}" x2="{X(i0+j):.1f}" y2="{Y(l[j]):.1f}" stroke="#335"/>' for j in range(n)]
    def T(i, p, txt, col, top):
        if i < i0: return
        sv.append(f'<circle cx="{X(i):.1f}" cy="{Y(p):.1f}" r="4" fill="{col}"/><text x="{X(i)-8:.1f}" y="{Y(p)+(-10 if top else 20):.1f}" '
                  f'font-size="14" font-weight="bold" fill="{col}">{txt} {p:.0f}</text>')
    for nm, sw_ in z['pts']:
        if nm == 'hi': continue
        T(sw_[2], sw_[1], nm, '#c22' if nm == 'A' else '#22c', (nm == 'A') == up)
    T(s['a'][0], s['a'][1], 'low' if up else 'high', '#22c', not up)
    T(s['H'][0], s['H'][1], 'high' if up else 'low', '#c22', up)
    lv = s['d'] * z['lvl']; bi, bp = s['buy']; side = 'BUY' if up else 'SELL'
    x3 = X(max(i0, [p for nm, p in z['pts'] if nm == '3'][0][2]))
    sv.append(f'<line x1="{x3:.1f}" y1="{Y(lv):.1f}" x2="{W-pad}" y2="{Y(lv):.1f}" stroke="#888" stroke-dasharray="6,4"/>'
              f'<text x="{W-pad-150}" y="{Y(lv)-6:.1f}" font-size="12" fill="#555">level 3 {lv:.2f}</text>')
    sv.append(f'<line x1="{X(s["H"][0]):.1f}" y1="{Y(s["H"][1]):.1f}" x2="{W-pad}" y2="{Y(s["H"][1]):.1f}" stroke="#0a7" stroke-width="2" stroke-dasharray="5,3"/>'
              f'<circle cx="{X(bi):.1f}" cy="{Y(bp):.1f}" r="7" fill="#0a7"/>'
              f'<text x="{X(bi)+10:.1f}" y="{Y(bp)+(30 if up else -18):.1f}" font-size="15" font-weight="bold" fill="#0a7">{side}</text>')
    for j in range(n):
        t = ix[i0 + j]
        if t.minute == 0 and t.hour % 3 == 0: sv.append(f'<text x="{X(i0+j):.1f}" y="{H_-6}" font-size="11" fill="#777">{t:%d %H:%M}</text>')
    head = f'<rect width="100%" height="100%" fill="#fff"/><text x="{pad}" y="24" font-size="17" font-weight="bold">{side} {ix[bi]:%a %d %b %Y %H:%M} (server), 1-minute</text>'
    open(path, 'w').write(f'<html><body style="margin:0"><svg width="{W}" height="{H_}" xmlns="http://www.w3.org/2000/svg" font-family="Arial">' + head + ''.join(sv) + '</svg></body></html>')


if __name__ == '__main__':
    month = sys.argv[1] if len(sys.argv) > 1 else '2026-11'
    df = load(); S, Z = find(df, month); ix = df.index
    zm = [z for z in Z if ix[z['t']].strftime('%Y-%m') == month]
    print(f'{month}: zones made {len(zm)} ({sum(z["d"] == 1 for z in zm)} buy, {sum(z["d"] == -1 for z in zm)} sell) | '
          f'setups {len(S)} ({sum(s["d"] == 1 for s in S)} buys, {sum(s["d"] == -1 for s in S)} sells)')
    for k, s in enumerate(S):
        p = dict((nm, sw_) for nm, sw_ in s['z']['pts'])
        print(k + 1, 'BUY ' if s['d'] == 1 else 'SELL', ix[s['buy'][0]].strftime('%a %d %b %H:%M'),
              '| A', f"{p['A'][1]:.0f}", '1', f"{p['1'][1]:.0f}", '2', f"{p['2'][1]:.0f}", '3', f"{p['3'][1]:.0f}",
              '| low', f"{s['a'][1]:.2f}", 'high', f"{s['H'][1]:.2f}", '| zone age', f"{(s['buy'][0]-s['z']['t'])/1440:.1f} d")
    if 'draw' in sys.argv:
        N = int(sys.argv[sys.argv.index('draw') + 1])
        for k, s in enumerate(S[:N]): draw(df, s, f'research/owner_examples_23dec/count_{month}_{k+1}.html')
