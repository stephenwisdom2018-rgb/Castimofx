"""Owner (28 Nov): M5 RSI 32 pullback trade (research/m5_pullback.py, G-H-I, 3R, stop cap $15). If it is STOPPED, the stop
sweeps G: wait for the structure again (new G = lowest low after the stop, H, I above it), enter on the H break with
a BIG target (3R / 5R / 8R / back to the top before the pullback). Up to 1-3 re-entries, each within 8 h of the last
stop. Same filters, stop $1 beyond the new G (min $5; cap $15 or $25). Own engine, one chain at a time, 0.01.
Arg: 2026 or 2025."""
import sys, itertools
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.day_stop as DS, research.day_stop_report as R, research.reentry_v2 as RV, research.more_trades as M
import research.basket_hedge as BH, research.m5_rsi_reentry as MR5, research.m5_pullback as PB
from research.zone_multi import MAX_SLIP

def find_entry(fi, d, start, end, cap):
    """G from `start` (moves with price), H, I above G, H break. Returns (u, entry, risk) or None."""
    df, sp = RV.prep[fi][0], RV.prep[fi][1]; o, h, l = df.open.to_numpy(), df.high.to_numpy(), df.low.to_numpy()
    idx = df.index; n = len(h); G = Gi = H = None; I_ok = False
    for v in range(start, end):
        ext = l[v] if d == 1 else h[v]
        if G is None or ((ext < G) if d == 1 else (ext > G)): G, Gi, H, I_ok = ext, v, None, False
        p = v - 3
        if p > Gi:
            ph = h[p] == h[p-3:p+4].max(); pl = l[p] == l[p-3:p+4].min()
            top, bot = (ph, pl) if d == 1 else (pl, ph); tp_, bp_ = (h[p], l[p]) if d == 1 else (l[p], h[p])
            if top: H, I_ok = tp_, False
            if bot and H is not None and ((bp_ > G) if d == 1 else (bp_ < G)): I_ok = True
        if H is not None and I_ok and v + 1 < n:
            u = v + 1
            if (h[u] > H) if d == 1 else (l[u] < H):
                if not M.keep(fi, idx[u], d): return None
                entry = H + (sp[u] if d == 1 else 0); op = o[u] + (sp[u] if d == 1 else 0)
                risk = max(abs(entry - G) + 1, 5)
                if (cap and risk > cap) or (op - entry) * d > MAX_SLIP * risk: return None
                if (op - entry) * d > 0: entry = op
                return u, entry, risk
    return None

INFO = []   # (entry time, exit time, d, entry) of every run_trade, for the midnight-close test

def run_trade(fi, d, u, entry, risk, tgt):
    r = _run_trade(fi, d, u, entry, risk, tgt); df = RV.prep[fi][0]; INFO.append((df.index[u], df.index[r[0]], d, entry, risk, tgt)); return r

def _run_trade(fi, d, u, entry, risk, tgt):
    df, sp = RV.prep[fi][0], RV.prep[fi][1]; h, l = df.high.to_numpy(), df.low.to_numpy(); n = len(h)
    stop = entry - d * risk
    for w in range(u, n):
        if (l[w] <= stop) if d == 1 else (h[w] + sp[w] >= stop): return w, -risk - 0.1
        if w > u and ((h[w] >= tgt) if d == 1 else (l[w] + sp[w] <= tgt)): return w, abs(tgt - entry) - 0.1
    return n - 1, 0.0

def chains(max_re, rr_re, cap_re=15, cap=15, rr1=3, hours=8, back=240, first=True):
    out = []
    for fi in range(len(RV.prep)):
        df = RV.prep[fi][0]; h, l = df.high.to_numpy(), df.low.to_numpy(); idx = df.index; n = len(h); busy = -1
        for t0, d in PB.events(fi, 32):
            if t0 <= busy or not (DS.S <= str(idx[t0]) < DS.E): continue
            top = h[max(0, t0 - back):t0].max() if d == 1 else l[max(0, t0 - back):t0].min()
            e = find_entry(fi, d, t0, min(n - 4, t0 + hours * 60), cap)
            if not e: continue
            u, entry, risk = e
            w, p = run_trade(fi, d, u, entry, risk, entry + d * rr1 * risk)
            if first: out.append((idx[u], idx[w], p, 0))
            busy = w; k = 0
            while p < 0 and k < max_re:
                e = find_entry(fi, d, w + 1, min(n - 4, w + 1 + hours * 60), cap_re)
                if not e: break
                u, entry, risk = e
                if rr_re == 'top': tgt = top if (top - entry) * d >= 3 * risk else entry + d * 3 * risk
                else: tgt = entry + d * rr_re * risk
                w, p = run_trade(fi, d, u, entry, risk, tgt); k += 1
                out.append((idx[u], idx[w], p, k)); busy = w
    return sorted((pd.Timestamp(a), pd.Timestamp(b), float(c), k) for a, b, c, k in out)

if __name__ == '__main__':
    kept = R.kept(BH.build())
    print(DS.Y, 'Robust+', {k: v for k, v in MR5.stats(kept).items() if k != 'months'}, flush=True)
    base = chains(0, 3); print(DS.Y, 'first trades only (3R)', MR5.stats([q[:3] for q in base]), flush=True)
    for max_re, rr_re, cap_re in itertools.product((1, 2, 3), (3, 5, 8, 'top'), (15, 25)):
        X = chains(max_re, rr_re, cap_re)
        re = [q[:3] for q in X if q[3] > 0]; allx = [q[:3] for q in X]
        a = MR5.stats(allx); r = pd.Series([q[2] for q in re])
        b = MR5.stats(kept + allx)
        print(DS.Y, f're x{max_re} tp{rr_re} cap{cap_re}', 'RE-ENTRIES', dict(n=len(r), P=round(r.sum()), W=round(100 * (r > 0).mean()) if len(r) else 0),
              'CHAIN', {k: a[k] for k in ('Profit', 'Trades', 'Win', 'MaxDD', 'GreenW', 'RedW', 'WorstW')}, 'TOGETHER', {k: b[k] for k in ('Profit', 'MaxDD')}, flush=True)
