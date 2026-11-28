"""Owner (28 Nov): when a structure FAILS (optionally only after price went back to F: --needf) (price passes G before H breaks), the area below that G becomes a zone with
resting orders (institutions, supply/demand traders). Every later return to it can be traded the ORIGINAL way with the
usual entry: G' = a 3-candle low inside the zone, H, I above G', BUY the break of H, stop $1 below G' (min $5), target
2R or 3R. Zone = from G down to the lowest low of the 4 h after the failure (mirror for sells). Memory 3 / 10 / 20 days
from the failure, up to N trades per zone, filters on, one trade at a time, own engine, 0.01. Arg: 2026 or 2025."""
import sys, itertools
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.day_stop as DS, research.day_stop_report as R, research.reentry_v2 as RV, research.more_trades as M
import research.basket_hedge as BH, research.m5_rsi_reentry as MR5, research.failed_structure as FS
from research.zone_multi import MAX_SLIP, Swing

SW = []
for df, *_ in RV.prep:
    h, l = df.high.to_numpy(), df.low.to_numpy(); sw = []
    for i in range(3, len(h) - 3):
        if h[i] == h[i-3:i+4].max(): sw.append(Swing('H', h[i], i, i + 3))
        if l[i] == l[i-3:i+4].min(): sw.append(Swing('L', l[i], i, i + 3))
    sw.sort(key=lambda x: (x.confirmed, 0 if x.kind == 'H' else 1)); SW.append((sw, np.array([x.confirmed for x in sw])))

def zone_trades(mem, max_per, rr, cap=None, after=240, need_f=False):
    """need_f: the zone only counts after price has gone back to F (the structure's high) after the failure."""
    cand = []
    for fi, d, H0, G0, t, F0 in FS.EV:
        df, sp = RV.prep[fi][0], RV.prep[fi][1]; o, h, l = df.open.to_numpy(), df.high.to_numpy(), df.low.to_numpy()
        idx = df.index; n = len(h); e4 = min(n - 1, t + after)
        X = l[t:e4 + 1].min() if d == 1 else h[t:e4 + 1].max()            # deepest point of the failure
        lo_, hi_ = (X, G0) if d == 1 else (G0, X)
        if hi_ - lo_ < 1: continue
        inz = lambda p: lo_ <= p <= hi_
        sw, conf = SW[fi]; start, end = e4, min(n - 2, t + mem * 1440); taken = 0
        if need_f:                                                       # wait until price is back at F
            if F0 is None: continue
            k = next((v for v in range(t, end) if ((h[v] >= F0) if d == 1 else (l[v] <= F0))), None)
            if k is None: continue
            X = l[t:k + 1].min() if d == 1 else h[t:k + 1].max()        # zone = G down to the lowest point before F
            lo_, hi_ = (X, G0) if d == 1 else (G0, X)
            if hi_ - lo_ < 1: continue
            start = k
        while taken < max_per:
            j = int(np.searchsorted(conf, start, side='right')); G = H = None; I_ok = False; tr = None
            gk, hk = ('L', 'H') if d == 1 else ('H', 'L')
            while j < len(sw) and sw[j].confirmed < end:
                x = sw[j]; j += 1
                if G is None:
                    if x.kind == gk and inz(x.price): G = x.price
                    continue
                if x.kind == gk:
                    if (x.price < G) if d == 1 else (x.price > G):
                        if inz(x.price): G, H, I_ok = x.price, None, False
                        else: G = H = None; I_ok = False           # zone broken through: wait for a new low inside
                    elif H is not None: I_ok = True
                else: H, I_ok = x.price, False
                if G is not None and H is not None and I_ok:
                    u = x.confirmed + 1; nxt = sw[j].confirmed if j < len(sw) else n
                    while u < min(nxt, end):
                        if (l[u] < G) if d == 1 else (h[u] > G): break
                        if (h[u] > H) if d == 1 else (l[u] < H): tr = (u, H, G); break
                        u += 1
                    if tr: break
            if not tr: break
            u, lvl, g = tr; start = u
            if not M.keep(fi, idx[u], d): continue
            entry = lvl + (sp[u] if d == 1 else 0); op = o[u] + (sp[u] if d == 1 else 0)
            risk = max(abs(entry - g) + 1, 5)
            if (cap and risk > cap) or (op - entry) * d > MAX_SLIP * risk: continue
            if (op - entry) * d > 0: entry = op
            stop, tgt = entry - d * risk, entry + d * rr * risk
            for w in range(u, n):
                if (l[w] <= stop) if d == 1 else (h[w] + sp[w] >= stop): cand.append((fi, u, w, -risk - 0.1)); break
                if w > u and ((h[w] >= tgt) if d == 1 else (l[w] + sp[w] <= tgt)): cand.append((fi, u, w, rr * risk - 0.1)); break
            taken += 1; start = w
    out = []; busy = {}
    for fi, u, w, p in sorted(set(cand), key=lambda x: (x[0], x[1])):     # one trade at a time per file
        if u <= busy.get(fi, -1): continue
        busy[fi] = w; idx = RV.prep[fi][0].index; out.append((idx[u], idx[w], p))
    return sorted((pd.Timestamp(a), pd.Timestamp(b), float(c)) for a, b, c in out if DS.S <= str(a) < DS.E)

if __name__ == '__main__':
    kept = R.kept(BH.build())
    nf = '--needf' in open('/proc/self/cmdline').read()
    for mem, mx, rr, cap in itertools.product((3, 10, 20), (1, 3, 10), (2, 3), (None, 15)):
        X = zone_trades(mem, mx, rr, cap, need_f=nf)
        if not X: print(DS.Y, f'mem{mem} per{mx} rr{rr} cap{cap}', 'none'); continue
        a = MR5.stats(X); b = MR5.stats(kept + X)
        print(DS.Y, f'mem{mem} per{mx} rr{rr} cap{cap}', 'ALONE', {k: a[k] for k in ('Profit', 'Trades', 'Win', 'MaxDD', 'GreenW', 'RedW', 'WorstW')},
              'TOGETHER', {k: b[k] for k in ('Profit', 'MaxDD')}, flush=True)
