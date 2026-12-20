"""Owner-approved picture (20 Dec 2026): F -> G1 sweeps E, the old buy (break of H above G1) FAILS: price falls
below G1; the next swing low is G2; price bounces, then comes back BELOW G2; under G2 small high H, pullback I,
wick break of H = BUY. Stop $10, target TP, one re-entry (A same price / B new sweep). Sells mirror."""
import sys; sys.path.insert(0, '.'); sys.path.insert(0, 'research')
import numpy as np, pandas as pd
from castimofx import load_csv
from castimofx.sweep import rsi, rsi_swings
import zone_structure as z, zone_reentry as zr

def run(fp, start, tp, how, failed_only=True):
    df = load_csv(fp); h, l = df.high.to_numpy(float), df.low.to_numpy(float); ph, pl = z.pivots(h, l, 3)
    sw = {}
    for s in rsi_swings(h, l, rsi(df.close.to_numpy(float)), 68, 32, True): sw.setdefault(s.confirmed, []).append(s)
    ev = []
    for conf, d, lvl, kind, gi in z.zones(df):
        if kind != 'G': continue
        end = min(len(df), conf + 1 + 90 * 1440)
        if failed_only and z.find_trade(conf + 1, d, lvl, 'OLD', h, l, ph, pl, end): continue
        tr = zr.find_gg(conf + 1, d, lvl, h, l, ph, pl, sw, end)
        if not tr or df.index[tr[0]] < pd.Timestamp(start): continue
        p, k = zr.play(tr[0], d, tr[1], 10, tp, h, l); ev.append((tr[0], k, p, 0))
        if p < 0 and how:
            r = zr.reentry(k, d, tr[1], how, h, l, ph, pl)
            if r: p2, k2 = zr.play(r[0], d, r[1], 10, tp, h, l); ev.append((r[0], k2, p2, 1))
    ev.sort(key=lambda x: x[1]); cs = np.cumsum([e[2] for e in ev])
    dd = (np.maximum.accumulate(cs) - cs).max() if len(cs) else 0
    opens = sorted([(a, 1) for a, b, p, _ in ev] + [(b, -1) for a, b, p, _ in ev]); cur = mx = 0
    for _, s in opens: cur += s; mx = max(mx, cur)
    mo = pd.Series([e[2] for e in ev], index=[df.index[e[1]] for e in ev]).groupby(lambda x: x.strftime('%Y-%m')).sum()
    first = [e for e in ev if e[3] == 0]
    return dict(setups=len(first), win=round(100 * np.mean([e[2] > 0 for e in first])), net=round(cs[-1]),
                drop=round(dd), max_open=mx, safe=round(1.5 * dd + 10 * mx), red=f'{(mo < 0).sum()}/{len(mo)}', months=mo)

if __name__ == '__main__':
    for fp, st in (('data/XAUUSDb_M1_2025-12_2026-11.csv', '2026-01-01'), ('data/XAUUSDb_M1_2025-01_2025-08.csv', '2025-01-01')):
        print(fp[22:29])
        for tp, how in ((50, None), (50, 'A'), (60, 'A'), (40, 'A')):
            r = run(fp, st, tp, how)
            print(f'  TP{tp} re {how}:', {k: v for k, v in r.items() if k != 'months'})
        print(run(fp, st, 50, 'A')['months'].round().to_string())
