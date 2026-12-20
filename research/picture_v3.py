"""Owner rule v3 (20 Dec 2026, from the owner's 15-16 Dec M1 charts). Buy shown, sell = mirror.
 1. A-F staircase from RSI swings (high = RSI 68 leg, low = RSI 32 leg).
 2. Price sweeps E -> low G1.
 3. Race after G1: price breaks G1 FIRST (before reaching F or breaking a swing high made after G1)
    -> G1 invalid, the next swing low is G2 and the zone is G2. Otherwise G1 stays the zone.
 4. Below the zone price may do anything, for any time. The buy comes when, with price below the zone,
    a REAL swing high H (RSI 68 leg, below the zone) is followed by a swing low I (RSI 32) and a wick
    breaks H -> BUY at H. Lower highs that are never broken = no trade, keep waiting.
python research/picture_v3.py   -> list of structures found (all points), used by research/draw_example.py
"""
import sys
sys.path.insert(0, '.'); sys.path.insert(0, 'research')
import numpy as np, pandas as pd
from castimofx import load_csv
import picture_fresh as pf

MEM = 30 * 1440
FTRADE = True  # Model 2: trade back past F (sell above F of a buy structure, buy below F of a sell structure)
LEAD = True   # only look for buys when the most recent structure on the left is a buy structure (and mirror)


def sell_above_f(a, t):
    """Model 2: G1 held and price went back above F -> sell structure above F (mirror of the buy below the zone)."""
    a['fs'] = True
    return dict(d=-a['d'], pts=a['pts'], G1=a['G1'], F=a['G1'][1], E=None, Z=(a['pts']['F'][0], a['F']),
                case='F sell', st='wait', zone_in=t, H=None, I=None, born=t)


def find(df):
    h, l, c = (df[k].to_numpy(float) for k in ('high', 'low', 'close'))
    sw = pf.swings(h, l, pf.rsi(c))
    known = {}
    for s in sw:
        known.setdefault(s[3], []).append(s)
    hist, seen, active, found = [], set(), [], []
    for t in range(len(h)):
        new = known.get(t, [])
        for s in new:
            hist.append(s)
            if len(hist) >= 6:
                k6 = hist[-6:]; kinds = ''.join(x[0] for x in k6); p = [x[1] for x in k6]
                for d, pat in ((1, 'LHLHLH'), (-1, 'HLHLHL')):
                    ok = kinds == pat and ((p[0] < p[2] < p[4] and p[1] < p[3] < p[5]) if d == 1
                                           else (p[0] > p[2] > p[4] and p[1] > p[3] > p[5]))
                    if ok and (d, k6[5][2]) not in seen:
                        seen.add((d, k6[5][2]))
                        if LEAD:   # owner: the newest structure leads; drop the other side's setups
                            active = [x for x in active if x['d'] == d]
                        active.append(dict(d=d, pts={n: (x[2], x[1]) for n, x in zip('ABCDEF', k6)},
                                           E=p[4], F=p[5], st='g1', born=t))
        keep, spawn = [], []
        for a in active:
            d = a['d']; lowk, highk = ('L', 'H') if d == 1 else ('H', 'L')
            bl = (lambda x, y: x < y) if d == 1 else (lambda x, y: x > y)
            lo_t, hi_t = (l[t], h[t]) if d == 1 else (h[t], l[t])
            if t - a['born'] > MEM:
                continue
            st = a['st']
            if st == 'g1':
                for s in new:
                    if s[0] == highk and bl(a['F'], s[1]): a['F'] = s[1]; a['pts']['F'] = (s[2], s[1])
                    elif s[0] == lowk:
                        if bl(s[1], a['E']): a.update(G1=(s[2], s[1]), st='race', H0=None)
                        else: a['st'] = 'dead'
            elif st == 'race':
                for s in new:
                    if s[0] == highk and a['H0'] is None: a['H0'] = s[1]
                if bl(lo_t, a['G1'][1]): a.update(st='g2', g1_broken=t)
                elif bl(a['F'], hi_t) or (a['H0'] is not None and bl(a['H0'], hi_t)):
                    a.update(st='below', Z=a['G1'], case='G1')
                    if FTRADE and bl(a['F'], hi_t):
                        spawn.append(sell_above_f(a, t))
            elif st == 'g2':
                for s in new:
                    if s[0] == lowk: a.update(G2=(s[2], s[1]), st='sweepG2', case='G2', Z=(s[2], s[1]))
            elif st == 'sweepG2':
                if bl(lo_t, a['Z'][1]): a.update(st='wait', zone_in=t, H=None, I=None)
            elif st == 'below':
                if FTRADE and not a.get('fs') and bl(a['F'], hi_t):
                    spawn.append(sell_above_f(a, t))
                if bl(lo_t, a['Z'][1]): a.update(st='wait', zone_in=t, H=None, I=None)
            elif st == 'wait':
                if a['H'] is not None and bl(a['H'][1], hi_t):
                    a.update(st='bought', buy=(t, a['H'][1]))
                else:
                    for s in new:
                        if s[0] == highk and s[2] > a['zone_in'] - 1 and bl(s[1], a['Z'][1]):
                            a['H'] = (s[2], s[1])                   # a real swing high under the zone
                            seg = slice(s[2], t + 1)
                            k = s[2] + (int(np.argmin(l[seg])) if d == 1 else int(np.argmax(h[seg])))
                            a['I'] = (k, l[k] if d == 1 else h[k])
                    if a['H'] is not None:                          # I = deepest point since H
                        if bl(lo_t, a['I'][1]): a['I'] = (t, lo_t)
            if a['st'] == 'bought':
                found.append(a)
            elif a['st'] != 'dead':
                keep.append(a)
        active = keep + spawn
    return found


if __name__ == '__main__':
    df = load_csv('data/XAUUSDb_M1_2025-12_2026-11.csv')
    f = find(df)
    for a in f[:40]:
        b = a['buy'][0]
        print(a['d'], a['case'], df.index[a['pts']['A'][0]], '-> buy', df.index[b], round(a['buy'][1], 2),
              'zone', round(a['Z'][1], 2), 'span h', round((b - a['pts']['A'][0]) / 60, 1))
    print(len(f), 'structures with a trade')
