"""Owner (28 Nov), failed-structure zones v3. A buy structure fails (price passes G; the lowest point of that drop = G2).
Then price rallies back to F (need='F') or above H. Only when price later comes BACK DOWN to G2 (the point of interest:
low within $tol above G2) do we look for the buy; if price goes more than $deep below G2 the zone is dead (no trade).
Entry ways after the touch:
  'limit': buy at G2 + tol on the touch, stop $deep + $1 below G2 (no RSI-50 side filter: price is falling)
  'bos'  : buy the sweep of the most recent 3-candle high before the lowest point since the touch
  'ghi'  : G' = lowest low since the touch, H', I' above G', buy the H' break
  'sghi' : owner: the touch counts once price sweeps the recent high (lows finished); then H, I, buy the H break
Stop $1 beyond G' (min $5) for bos/ghi. Target 2R + $add per earlier failure in the zone, up to `tries` attempts,
memory 10 days after the rally. Filters on, one trade at a time, own engine, 0.01, sells mirror. Arg: 2026 or 2025."""
import sys, itertools
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.day_stop as DS, research.day_stop_report as R, research.reentry_v2 as RV, research.more_trades as M
import research.basket_hedge as BH, research.m5_rsi_reentry as MR5, research.failed_structure as FS
from research.zone_multi import MAX_SLIP

def attempt(fi, d, X, start, end, way, tol, deep):
    df, sp = RV.prep[fi][0], RV.prep[fi][1]; o, h, l = df.open.to_numpy(), df.high.to_numpy(), df.low.to_numpy(); n = len(h)
    armed = False; G = Gi = H = None; I_ok = False; recent = None; last_top = None; swept = way != 'sghi'; Ss = -1
    for v in range(start, end):
        ext = l[v] if d == 1 else h[v]
        if (ext < X - deep) if d == 1 else (ext > X + deep): return 'dead'
        p = v - 3; top = None
        if p >= 3 and p > start:
            if d == 1 and h[p] == h[p-3:p+4].max(): top = h[p]
            if d == -1 and l[p] == l[p-3:p+4].min(): top = l[p]
        if not armed:
            if top is not None: last_top = top
            if (ext <= X + tol) if d == 1 else (ext >= X - tol):
                armed = True
                if way == 'limit':                       # price is falling into G2: RSI-50 side filter skipped
                    tt = df.index[v]; f = M.FEAT[fi].loc[tt]
                    if tt.hour in (15, 23) or tt.hour in M.SKIP_HOURS: return None
                    if not M.NO_CONS and (f.rng60 < 0.6 or 25 < f.adx <= 35): return None
                    lv = X + tol if d == 1 else X - tol
                    entry = min(lv, o[v]) + sp[v] if d == 1 else max(lv, o[v])
                    stop = X - deep - 1 if d == 1 else X + deep + 1 + sp[v]
                    return v, entry, max(abs(entry - stop), 5)
                G, Gi, recent = ext, v, last_top
            continue
        if (ext < G) if d == 1 else (ext > G):
            G, Gi, H, I_ok = ext, v, None, False; recent = last_top
            if way == 'sghi': swept = False
        if not swept:                                   # sghi: wait for the sweep of the recent high (lows finished)
            if top is not None: last_top = top
            if recent is not None and ((h[v] > recent) if d == 1 else (l[v] < recent)): swept, Ss, H, I_ok = True, v, None, False
            continue
        if top is not None:
            last_top = top
            if p > Gi and p > Ss: H, I_ok = top, False
        if p > Gi:
            bot = (l[p] == l[p-3:p+4].min()) if d == 1 else (h[p] == h[p-3:p+4].max())
            bp = l[p] if d == 1 else h[p]
            if bot and H is not None and ((bp > G) if d == 1 else (bp < G)): I_ok = True
        lvl = None
        if v + 1 < n:
            if way in ('ghi', 'sghi') and H is not None and I_ok: lvl = H
            if way == 'bos' and recent is not None and ((recent > G) if d == 1 else (recent < G)): lvl = recent
        if lvl is not None:
            u = v + 1
            if (h[u] > lvl) if d == 1 else (l[u] < lvl):
                if not M.keep(fi, df.index[u], d): return None
                entry = lvl + (sp[u] if d == 1 else 0); op = o[u] + (sp[u] if d == 1 else 0)
                risk = max(abs(entry - G) + 1, 5)
                if (op - entry) * d > MAX_SLIP * risk: return None
                if (op - entry) * d > 0: entry = op
                return u, entry, risk
    return None

def run(need, way, tol, deep, add, tries, mem=10, rr=2):
    cand = []
    for fi, d, H0, G0, t, F0 in FS.EV:
        df, sp = RV.prep[fi][0], RV.prep[fi][1]; h, l = df.high.to_numpy(), df.low.to_numpy(); n = len(h)
        lvl = H0 if need == 'H' else F0
        if lvl is None: continue
        k = next((v for v in range(t, min(n - 1, t + mem * 1440)) if ((h[v] > lvl) if d == 1 else (l[v] < lvl))), None)
        if k is None: continue
        X = l[t:k + 1].min() if d == 1 else h[t:k + 1].max()            # G2 = lowest point of the failure
        end = min(n - 4, k + mem * 1440); s = k + 1; fails = 0
        while fails < tries:
            a = attempt(fi, d, X, s, end, way, tol, deep)
            if not a or a == 'dead': break
            u, entry, risk = a
            tgt = entry + d * (rr * risk + fails * add); stop = entry - d * risk; res = None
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
    for need, way, tol, deep, add, tries in itertools.product(('F', 'H'), ('limit', 'bos', 'ghi'), (0, 2, 5), (3, 5, 10), (0, 20), (1, 3)):
        X = run(need, way, tol, deep, add, tries)
        tag = f'need{need} {way} tol{tol} deep{deep} add{add} tries{tries}'
        if not X: print(DS.Y, tag, 'none', flush=True); continue
        a = MR5.stats(X); b = MR5.stats(kept + X)
        print(DS.Y, tag, 'ALONE', {k: a[k] for k in ('Profit', 'Trades', 'Win', 'MaxDD', 'GreenW', 'RedW', 'WorstW')},
              'TOGETHER', {k: b[k] for k in ('Profit', 'MaxDD')}, 'M', a['months'], flush=True)
