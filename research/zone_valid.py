"""Owner (20 Dec 2026): a G zone stays VALID while price never sweeps it. Price may go back up to F or anywhere
and form other zones; every time it comes back to G, buy there. If price sweeps G, G is dead and the next RSI swing
low below it (G2) becomes the valid zone (then G3, ...). All zones, also those that already bought; a zone may buy
again on every return while it is valid. Sells are the mirror.

Return = price first moves AWAY $ (default 10) from the zone, then comes back within NEAR $ (2) of it.
Entry  T1 = buy at the zone level on the return (limit at zone + NEAR)
       T2 = after the return, small high H / pullback I (I not past the zone), buy the wick break of H.
Trade: stop $10, target TP, one re-entry at the same price after a stop (same target). Memory 90 days.
"""
import sys
sys.path.insert(0, '.'); sys.path.insert(0, 'research')
import numpy as np, pandas as pd
from castimofx import load_csv
from castimofx.sweep import rsi, rsi_swings
import zone_structure as z
from zone_reentry import play, reentry

AWAY, NEAR, MEM = 10.0, 2.0, 90 * 1440


def zone_entries(df, trig):
    h, l = df['high'].to_numpy(float), df['low'].to_numpy(float)
    ph, pl = z.pivots(h, l, 3)
    sw_by_conf = {}
    for s in rsi_swings(h, l, rsi(df['close'].to_numpy(float)), 68, 32, True):
        sw_by_conf.setdefault(s.confirmed, []).append(s)
    ent = []
    for conf, d, g, kind, gi in z.zones(df):
        if kind != 'G':
            continue
        past = (lambda p, lv: p < lv - 0.01) if d == 1 else (lambda p, lv: p > lv + 0.01)
        lowk = 'L' if d == 1 else 'H'
        hi, lo = (ph, pl) if d == 1 else (pl, ph)
        Z, dead, away, back = g, False, False, False
        H = I = None
        t = conf + 1
        end = min(len(df), conf + MEM)
        while t < end:
            ext_lo = l[t] if d == 1 else h[t]
            ext_hi = h[t] if d == 1 else l[t]
            if dead:                                   # waiting for the next swing low past the dead zone
                for s in sw_by_conf.get(t, []):
                    if s.kind == lowk and past(s.price, Z):
                        Z, dead, away, back, H, I = s.price, False, False, False, None, None
                t += 1
                continue
            if past(ext_lo, Z):                        # zone swept: no longer valid
                dead = True
                t += 1
                continue
            if not away:
                if (ext_hi - Z) * d >= AWAY:
                    away = True
                t += 1
                continue
            if not back:
                if (ext_lo - Z) * d <= NEAR:
                    back = True
                    if trig == 'T1':
                        ent.append((t, d, Z + d * NEAR))
                        away = back = False            # needs a new move away before the next buy
                t += 1
                continue
            # T2: structure after the return
            if H and I and I[0] > H[0] and ((h[t] > H[1]) if d == 1 else (l[t] < H[1])):
                ent.append((t, d, H[1]))
                away = back = False
                H = I = None
                t += 1
                continue
            p = hi.get(t)
            if p:
                H, I = p, None
            q = lo.get(t)
            if q and H and q[0] > H[0]:
                I = q
            t += 1
    return ent


def score(df, ent, start, tp, re_on):
    h, l = df['high'].to_numpy(float), df['low'].to_numpy(float)
    ph, pl = z.pivots(h, l, 3)
    seen = set()
    n = w = 0
    net = 0.0
    for t, d, e in sorted(ent):
        if df.index[t] < pd.Timestamp(start) or (t, d) in seen:
            continue
        seen.add((t, d))                               # zones touched on the same bar = one trade
        p, k = play(t, d, e, 10, tp, h, l)
        n += 1; w += p > 0; net += p
        if p < 0 and re_on:
            r = reentry(k, d, e, 'A', h, l, ph, pl)
            if r:
                p2, _ = play(r[0], d, r[1], 10, tp, h, l)
                net += p2
    return n, round(100 * w / max(n, 1)), round(net)


if __name__ == '__main__':
    for fp, start in (('data/XAUUSDb_M1_2025-12_2026-11.csv', '2026-01-01'), ('data/XAUUSDb_M1_2025-01_2025-08.csv', '2025-01-01')):
        df = load_csv(fp)
        print('\n', fp)
        for trig in ('T1', 'T2'):
            ent = zone_entries(df, trig)
            for tp in (40, 50, 60):
                for re_on in (False, True):
                    n, w, net = score(df, ent, start, tp, re_on)
                    print(f'  {trig} TP{tp} {"re A" if re_on else "    "}: trades {n:5}, win {w:3}%, net {net:+6}')
