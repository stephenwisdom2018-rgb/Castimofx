"""Owner (20 Dec 2026): zones below G2 (buy) and above F (sell) take a SMALL stop and a BIG target.
First trade: stop $10, target $40+ . If the stop is hit, re-enter once:
  A = same entry price again (stop order back at H),
  B = wait for a new small high / pullback / wick break of that high (sweep of the previous high).
Re-entry: stop $10, target $10 (owner) or the same big target. Memory 90 days. Uses research/zone_structure.py."""
import sys, os
sys.path.insert(0, '.'); sys.path.insert(0, 'research')
import numpy as np, pandas as pd
from castimofx import load_csv
import zone_structure as z

SP = 0.20
HOR = 5 * 1440      # max bars a trade or a re-entry wait may last


def play(t, d, lvl, sl, tp, h, l):
    """Stop/limit at lvl from bar t. Returns (pnl, exit_bar)."""
    e = lvl + (SP if d == 1 else 0)
    stop, tgt = e - d * sl, e + d * tp
    for k in range(t, min(len(h), t + HOR)):
        if (l[k] <= stop) if d == 1 else (h[k] + SP >= stop):
            return -sl, k
        if k > t and ((h[k] >= tgt) if d == 1 else (l[k] + SP <= tgt)):
            return tp, k
    k = min(len(h), t + HOR) - 1
    c = (l[k] + h[k]) / 2
    return (c - e) * d, k


def reentry(ts, d, lvl, how, h, l, ph, pl):
    """Bar of the re-entry after a stop at bar ts, and its level."""
    end = min(len(h), ts + 1440)
    if how == 'A':
        for k in range(ts + 1, end):
            if (h[k] > lvl) if d == 1 else (l[k] < lvl):
                return k, lvl
        return None
    hi, lo = (ph, pl) if d == 1 else (pl, ph)
    H = I = None
    for k in range(ts + 1, end):
        if H and I and I[0] > H[0] and ((h[k] > H[1]) if d == 1 else (l[k] < H[1])):
            return k, H[1]
        p = hi.get(k)
        if p and p[0] > ts:
            H, I = p, None
        q = lo.get(k)
        if q and H and q[0] > H[0]:
            I = q
    return None


def find_gg(t0, d, g1, h, l, ph, pl, sw_by_conf, end):
    """Owner rule: G1 swept, the next RSI swing low below G1 is G2, G2 swept too, then below G2:
    small high H (under G2), pullback I, buy the wick break of H. Returns (bar, level) or None."""
    lowk = 'L' if d == 1 else 'H'
    below = lambda a, b: a < b if d == 1 else a > b
    stage, g2 = 0, None
    H = I = None
    hi, lo = (ph, pl) if d == 1 else (pl, ph)
    for t in range(t0, end):
        if stage == 0:                                  # wait for G1 to be swept
            if below(l[t] if d == 1 else h[t], g1):
                stage = 1
            continue
        if stage == 1:                                  # G2 = the next confirmed RSI swing low past G1
            for s in sw_by_conf.get(t, []):
                if s.kind == lowk and s.index >= t0 and below(s.price, g1):
                    g2, stage = s.price, 2
            continue
        if stage == 2:                                  # wait for G2 to be swept
            if below(l[t] if d == 1 else h[t], g2):
                stage = 3
            continue
        if H and I and I[0] > H[0] and ((h[t] > H[1]) if d == 1 else (l[t] < H[1])):
            return t, H[1]
        p = hi.get(t)
        if p and below(p[1], g2):
            H, I = p, None
        q = lo.get(t)
        if q and H and q[0] > H[0]:
            I = q
    return None


def run(df, start, tps=(40, 50, 60), unbought_only=False, combos=None, gg=False):
    h, l = df['high'].to_numpy(float), df['low'].to_numpy(float)
    ph, pl = z.pivots(h, l, 3)
    z.MAX_DAYS = 90
    from castimofx.sweep import rsi, rsi_swings
    sw_by_conf = {}
    for s_ in rsi_swings(h, l, rsi(df['close'].to_numpy(float)), 68, 32, True):
        sw_by_conf.setdefault(s_.confirmed, []).append(s_)
    trades = []
    for conf, d, lvl, kind, gi in z.zones(df):
        m = 'G2' if kind == 'G' else 'F1'
        end = min(len(df), conf + 1 + 90 * 1440)
        if unbought_only and kind == 'G' and z.find_trade(conf + 1, d, lvl, 'OLD', h, l, ph, pl, end):
            continue  # owner: a zone that already bought (old buy above G) is forgotten
        if gg and kind == 'G':
            tr = find_gg(conf + 1, d, lvl, h, l, ph, pl, sw_by_conf, end)
        else:
            tr = z.find_trade(conf + 1, d, lvl, m, h, l, ph, pl, end)
        if tr and df.index[tr[0]] >= pd.Timestamp(start):
            trades.append((m, d, tr[0], tr[1]))
    rows = []
    for tp in tps:
        for how in ('none', 'A', 'B'):
            for rtp in ((10, tp) if how != 'none' else (0,)):
                if combos and (tp, how, rtp) not in combos:
                    continue
                for m in ('G2', 'F1'):
                    n = w = re_n = re_w = 0
                    pnl = []
                    for mm, d, t, e in trades:
                        if mm != m:
                            continue
                        p, k = play(t, d, e, 10, tp, h, l)
                        n += 1; w += p > 0; tot = p
                        if p < 0 and how != 'none':
                            r = reentry(k, d, e, how, h, l, ph, pl)
                            if r:
                                p2, _ = play(r[0], d, r[1], 10, rtp, h, l)
                                re_n += 1; re_w += p2 > 0; tot += p2
                        pnl.append(tot)
                    rows.append(dict(zone='below G2' if m == 'G2' else 'above F', tp=tp, re=how, re_tp=rtp,
                                     trades=n, win=round(100 * w / n), re_trades=re_n,
                                     re_win=round(100 * re_w / re_n) if re_n else 0, net=round(sum(pnl))))
    return pd.DataFrame(rows)


if __name__ == '__main__':
    pd.set_option('display.width', 200)
    for fp, start in (('data/XAUUSDb_M1_2025-12_2026-11.csv', '2026-01-01'), ('data/XAUUSDb_M1_2025-01_2025-08.csv', '2025-01-01')):
        print('\n', fp)
        df = load_csv(fp)
        best = {(50, 'none', 0), (60, 'none', 0), (60, 'A', 60), (50, 'B', 50), (50, 'A', 50)}
        best |= {(40, 'none', 0), (40, 'B', 40)}
        for u, gg in ((True, False), (False, True), (True, True)):
            r = run(df, start, (40, 50, 60), u, best, gg)
            print(('G1+G2 SWEPT, ' if gg else 'ONE SWEEP, ') + ('NEVER-BOUGHT ZONES' if u else 'ALL ZONES'))
            print(r[r.zone == 'below G2'].to_string(index=False))
