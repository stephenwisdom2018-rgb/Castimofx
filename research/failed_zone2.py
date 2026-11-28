"""Owner (28 Nov), failed-structure zones v2. A buy structure fails (price passes G before H breaks). The zone (G down to
the lowest point before the rally) counts only once price goes back ABOVE H (need='H') or to F (need='F'). Later
returns into the zone are bought:
  way 'ghi': G' = lowest low inside the zone since price came back, H' after it, I' above G', buy the H' break
  way 'bos': buy when price sweeps the most recent 3-candle high that formed before G' (the recent high)
Stop $1 below G' (min $5). Target 2R; after each failed attempt in the same zone the next target grows by $add
(owner: "every failed time adds $10-$20"). Up to `tries` attempts per zone, stop trying after a win, memory `mem`
days after the rally. If price goes $15 below the zone the zone is dead. Filters on, one trade at a time, own engine,
0.01, sells mirror. Arg: 2026 or 2025."""
import sys, itertools
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.day_stop as DS, research.day_stop_report as R, research.reentry_v2 as RV, research.more_trades as M
import research.basket_hedge as BH, research.m5_rsi_reentry as MR5, research.failed_structure as FS
from research.zone_multi import MAX_SLIP

def attempt(fi, d, lo_, hi_, start, end, way):
    df, sp = RV.prep[fi][0], RV.prep[fi][1]; o, h, l = df.open.to_numpy(), df.high.to_numpy(), df.low.to_numpy(); n = len(h)
    G = Gi = H = None; I_ok = False; recent = None; last_top = None
    inside = lambda p: (p <= hi_) if d == 1 else (p >= lo_)
    dead = lambda p: (p < lo_ - 15) if d == 1 else (p > hi_ + 15)
    for v in range(start, end):
        ext = l[v] if d == 1 else h[v]
        if dead(ext): return 'dead'
        p = v - 3
        top = None
        if p >= 3 and p > start:
            if d == 1 and h[p] == h[p-3:p+4].max(): top = h[p]
            if d == -1 and l[p] == l[p-3:p+4].min(): top = l[p]
        if inside(ext) and (G is None or ((ext < G) if d == 1 else (ext > G))):
            G, Gi, H, I_ok = ext, v, None, False; recent = last_top
        if top is not None:
            last_top = top
            if G is not None and p > Gi: H, I_ok = top, False
        if G is not None and p > Gi and p >= 3:
            bot = (l[p] == l[p-3:p+4].min()) if d == 1 else (h[p] == h[p-3:p+4].max())
            bp = l[p] if d == 1 else h[p]
            if bot and H is not None and ((bp > G) if d == 1 else (bp < G)): I_ok = True
        lvl = None
        if G is not None and v + 1 < n:
            if way == 'ghi' and H is not None and I_ok: lvl = H
            if way == 'bos' and recent is not None and ((recent > G) if d == 1 else (recent < G)): lvl = recent
        if lvl is not None:
            u = v + 1
            if (h[u] > lvl) if d == 1 else (l[u] < lvl):
                if not M.keep(fi, df.index[u], d): G = None; continue
                entry = lvl + (sp[u] if d == 1 else 0); op = o[u] + (sp[u] if d == 1 else 0)
                risk = max(abs(entry - G) + 1, 5)
                if (op - entry) * d > MAX_SLIP * risk: G = None; continue
                if (op - entry) * d > 0: entry = op
                return u, entry, risk
    return None

def run(need, way, add, tries, mem, after=240):
    cand = []
    for fi, d, H0, G0, t, F0 in FS.EV:
        df, sp = RV.prep[fi][0], RV.prep[fi][1]; h, l = df.high.to_numpy(), df.low.to_numpy(); n = len(h)
        lvl = H0 if need == 'H' else F0
        if lvl is None: continue
        k = next((v for v in range(t, min(n - 1, t + mem * 1440)) if ((h[v] > lvl) if d == 1 else (l[v] < lvl))), None)
        if k is None: continue
        X = l[t:k + 1].min() if d == 1 else h[t:k + 1].max()
        lo_, hi_ = (X, G0) if d == 1 else (G0, X)
        if hi_ - lo_ < 1: continue
        end = min(n - 4, k + mem * 1440); s = k + 1; fails = 0
        while fails < tries:
            a = attempt(fi, d, lo_, hi_, s, end, way)
            if not a or a == 'dead': break
            u, entry, risk = a
            tgt = entry + d * (2 * risk + fails * add); stop = entry - d * risk; res = None
            for w in range(u, n):
                if (l[w] <= stop) if d == 1 else (h[w] + sp[w] >= stop): res = (w, -risk - 0.1); break
                if w > u and ((h[w] >= tgt) if d == 1 else (l[w] + sp[w] <= tgt)): res = (w, abs(tgt - entry) - 0.1); break
            if res is None: break
            cand.append((fi, u, res[0], res[1]))
            if res[1] > 0: break
            fails += 1; s = res[0] + 1
    out = []; busy = {}
    for fi, u, w, p in sorted(set(cand), key=lambda x: (x[0], x[1])):
        if u <= busy.get(fi, -1): continue
        busy[fi] = w; idx = RV.prep[fi][0].index; out.append((idx[u], idx[w], p))
    return sorted((pd.Timestamp(a), pd.Timestamp(b), float(c)) for a, b, c in out if DS.S <= str(a) < DS.E)

if __name__ == '__main__':
    kept = R.kept(BH.build())
    for need, way, add, tries, mem in itertools.product(('H', 'F'), ('ghi', 'bos'), (0, 10, 20), (1, 3, 5), (3, 10)):
        X = run(need, way, add, tries, mem)
        tag = f'need{need} {way} add{add} tries{tries} mem{mem}'
        if not X: print(DS.Y, tag, 'none', flush=True); continue
        a = MR5.stats(X); b = MR5.stats(kept + X)
        print(DS.Y, tag, 'ALONE', {k: a[k] for k in ('Profit', 'Trades', 'Win', 'MaxDD', 'GreenW', 'RedW', 'WorstW')},
              'TOGETHER', {k: b[k] for k in ('Profit', 'MaxDD')}, flush=True)
