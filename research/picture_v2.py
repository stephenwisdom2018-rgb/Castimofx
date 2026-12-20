"""Owner rule v2 (20 Dec 2026), VALIDITY first (no money):
A-F staircase (buy). Price sweeps E -> G1. Then a race:
  * G1 broken FIRST (before price gets back to F or sweeps any high made after G1) -> G1 invalid,
    the next swing low is G2; when price sweeps G2 -> look for the buy BELOW G2.
  * price goes up first (reaches F or sweeps a high after G1) without breaking G1 -> G1 stays valid;
    when price later comes back below G1 -> look for the buy BELOW G1.
Buy = under the zone level: small high h (3-bar pivot), pullback i, wick break of h. Sell = mirror.
VALID trade = after the buy, price reaches F before it breaks the lowest low made under the zone.

python research/picture_v2.py            (RSI lines 68/32; env LV=65 for 65/35)
"""
import os, sys
sys.path.insert(0, '.'); sys.path.insert(0, 'research')
import numpy as np, pandas as pd
from castimofx import load_csv
import picture_fresh as pf

LV = float(os.environ.get('LV', 68))
pf.HI, pf.LO = LV, 100 - LV
PIV, MEM = 3, 90 * 1440


def run(df):
    h, l, c = (df[k].to_numpy(float) for k in ('high', 'low', 'close'))
    sw = pf.swings(h, l, pf.rsi(c))
    known = {}
    for s in sw:
        known.setdefault(s[3], []).append(s)
    ph, pl = {}, {}
    for i in range(PIV, len(h) - PIV):
        if h[i] == h[i - PIV:i + PIV + 1].max(): ph[i + PIV] = (i, h[i])
        if l[i] == l[i - PIV:i + PIV + 1].min(): pl[i + PIV] = (i, l[i])
    hist, seen, active, out = [], set(), [], []
    stair = 0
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
                        seen.add((d, k6[5][2])); stair += 1
                        active.append(dict(d=d, E=p[4], F=p[5], st='g1', born=t, t0=t))
        keep, new_sells = [], []
        for a in active:
            d = a['d']; lowk, highk = ('L', 'H') if d == 1 else ('H', 'L')
            bl = (lambda x, y: x < y) if d == 1 else (lambda x, y: x > y)   # x is beyond y on the low side
            lo_t, hi_t = (l[t], h[t]) if d == 1 else (h[t], l[t])
            if t - a['born'] > MEM:
                out.append(dict(d=d, stage=a['st'], t0=a['t0']))
                continue
            st = a['st']
            if st == 'back' and a.get('case') == 'G1' and not a.get('fs') and bl(a['F'], hi_t):
                a['fs'] = True                                                # F taken later (after an H sweep)
                new_sells.append(dict(d=-d, E=None, F=a['G1'], Z=a['F'], st='struct', hh=None, ii=None,
                                      bot=hi_t, born=t, t0=a['t0'], case='F sell'))
            if st == 'g1':
                for s in new:
                    if s[0] == highk and bl(a['F'], s[1]): a['F'] = s[1]
                    elif s[0] == lowk:
                        if bl(s[1], a['E']): a.update(G1=s[1], st='race', H=None, gt=t)
                        else: a['st'] = 'nosweep'
            elif st == 'race':
                for s in new:
                    if s[0] == highk and a['H'] is None: a['H'] = s[1]
                if bl(lo_t, a['G1']):
                    a.update(st='g2', case='G2')                              # G1 broken first: invalid
                elif bl(a['F'], hi_t) or (a['H'] is not None and bl(a['H'], hi_t)):
                    a.update(st='back', Z=a['G1'], case='G1')                 # went up first: G1 stays valid
                    a['fs'] = bl(a['F'], hi_t)
                    if a['fs']:                                       # owner: back above F -> SELL there
                        new_sells.append(dict(d=-d, E=None, F=a['G1'], Z=a['F'], st='struct', hh=None, ii=None,
                                              bot=hi_t, born=t, t0=a['t0'], case='F sell'))
            elif st == 'g2':
                for s in new:
                    if s[0] == lowk: a.update(G2=s[1], st='sweepG2')
            elif st == 'sweepG2':
                if bl(lo_t, a['G2']): a.update(st='struct', Z=a['G2'], hh=None, ii=None, bot=lo_t)
            elif st == 'back':
                if bl(lo_t, a['Z']): a.update(st='struct', hh=None, ii=None, bot=lo_t)
            elif st == 'struct':
                if bl(lo_t, a['bot']): a['bot'] = lo_t
                hh, ii = a['hh'], a['ii']
                if hh and ii and ii[0] > hh[0] and bl(hh[1], hi_t):
                    a.update(st='bought', bar=t, entry=hh[1])
                else:
                    p_ = (ph if d == 1 else pl).get(t); q_ = (pl if d == 1 else ph).get(t)
                    if p_ and bl(p_[1], a['Z']): a['hh'], a['ii'] = p_, None
                    if q_ and a['hh'] and q_[0] > a['hh'][0]: a['ii'] = q_
            elif st == 'bought':
                # valid = reaches F before breaking the bottom of the zone
                if bl(lo_t, a['bot']): a.update(st='wrong', end=t)
                elif bl(a['F'], hi_t): a.update(st='valid', end=t)
            if a['st'] in ('nosweep', 'valid', 'wrong'):
                out.append(dict(d=d, stage=a['st'], case=a.get('case'), t0=a['t0'], bar=a.get('bar'),
                                end=a.get('end'), entry=a.get('entry'), F=a['F'], Z=a.get('Z'), bot=a.get('bot')))
            else:
                keep.append(a)
        active = keep + new_sells
    for a in active:
        out.append(dict(d=a['d'], stage=a['st'], case=a.get('case'), t0=a['t0']))
    return pd.DataFrame(out), stair


if __name__ == '__main__':
    for fp, start in (('data/XAUUSDb_M1_2025-12_2026-11.csv', '2026-01-01'), ('data/XAUUSDb_M1_2025-01_2025-08.csv', '2025-01-01')):
        df = load_csv(fp)
        r, _ = run(df)
        r = r[[df.index[i] >= pd.Timestamp(start) for i in r.t0]]
        days = df.index[df.index >= pd.Timestamp(start)].normalize().nunique()
        rr = r[r.case != 'F sell']; n = len(rr); sweep = (rr.stage != 'nosweep').sum()
        bought = r.stage.isin(['bought', 'valid', 'wrong']).sum()
        v, w = (r.stage == 'valid').sum(), (r.stage == 'wrong').sum()
        print(f'\n{fp} (RSI {LV:.0f}/{100-LV:.0f}, {days} trading days)')
        print(f'  A-F structures   : {n}  ({n/days:.1f} a day)')
        print(f'  swept E (G1)     : {sweep}  ({sweep/days:.1f} a day)')
        for cs in ('G1', 'G2', 'F sell'):
            x = r[r.case == cs]
            b = x.stage.isin(['bought', 'valid', 'wrong']).sum(); vv = (x.stage == 'valid').sum(); ww = (x.stage == 'wrong').sum()
            print(f'  {("sell above F" if cs == "F sell" else "buy below " + cs):16}: setups {len(x)}, bought {b}, reached F {vv}, broke the bottom {ww}, '
                  f'valid {100*vv/max(vv+ww,1):.0f}%')
        print(f'  ALL buys/sells   : {bought} ({bought/days:.1f} a day), valid {v}, wrong {w} -> {100*v/max(v+w,1):.0f}% valid')
