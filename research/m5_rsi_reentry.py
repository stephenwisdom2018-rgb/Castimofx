"""Owner (28 Nov): after a trade hits its stop, price keeps going against it until RSI 14 on the M5 chart reaches 30 (for a
stopped buy; 70 for a stopped sell). Then back on M1: the lowest low since the stop is G (it moves if price goes lower),
then H (3-candle high after G), then I (3-candle low above G), and BUY the break of H (same rules as the zone trades):
stop $1 below G (min $5), target 2x risk. Sells mirror. Within 24 h of the stop, one per stopped trade, filters on.
Stopped trades = Robust+ main, E-A zone, zone micro, double bottom (and their 3-micro re-entries if REENTRY_OF_3M).
Tested inside the day rule and as its own engine. Real fills, 0.01. Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.more_opps as O, research.day_stop as DS, research.day_stop_report as R, research.micro3_reentry as MR
import research.reentry_v2 as RV, research.more_trades as M, research.basket_hedge as BH
from research.zone_multi import MAX_SLIP
from castimofx.sweep import rsi

R5 = []                                        # M5 RSI known at each M1 bar (last finished 5-minute bar)
for df, *_ in RV.prep:
    c5 = df.close.resample('5min').last().dropna()               # MT5 M5 bars (10:00 = M1 bars 10:00-10:04)
    r5 = pd.Series(rsi(c5.to_numpy(float)), index=c5.index + pd.Timedelta(minutes=4))   # known at the 10:04 M1 close
    R5.append(r5.reindex(df.index, method='ffill').to_numpy())

def piv(h, l, p):
    return h[p] == h[p-3:p+4].max(), l[p] == l[p-3:p+4].min()

def reentry(fi, d, ex, lo=30, cap=None, hours=24):
    df, sp = RV.prep[fi][0], RV.prep[fi][1]; o, h, l = df.open.to_numpy(), df.high.to_numpy(), df.low.to_numpy()
    idx = df.index; n = len(h); j = idx.get_loc(ex); end = min(n - 4, j + hours * 60); r5 = R5[fi]
    hot = False; G = Gi = None; H = None; I_ok = False
    for v in range(j + 1, end):
        if not hot:
            if (r5[v] <= lo) if d == 1 else (r5[v] >= 100 - lo): hot = True
            else: continue
        # G = most extreme price since the stop (moves with price); a new extreme resets H and I
        ext = l[j + 1:v + 1].min() if d == 1 else h[j + 1:v + 1].max()
        if G is None or ((ext < G) if d == 1 else (ext > G)):
            G = ext; Gi = v; H = None; I_ok = False
        p = v - 3                                   # 3-candle pivot confirmed at this bar
        if p > Gi:
            ph, pl = piv(h, l, p)
            if d == 1:
                if ph: H, I_ok = h[p], False
                if pl and H is not None and l[p] > G: I_ok = True
            else:
                if pl: H, I_ok = l[p], False
                if ph and H is not None and h[p] < G: I_ok = True
        if H is not None and I_ok and v + 1 < n:
            u = v + 1
            if (h[u] > H) if d == 1 else (l[u] < H):
                if not M.keep(fi, idx[u], d): return None
                entry = H + (sp[u] if d == 1 else 0); op = o[u] + (sp[u] if d == 1 else 0)
                risk = max(abs(entry - G) + 1, 5)
                if cap and risk > cap: return None
                if (op - entry) * d > MAX_SLIP * risk: return None
                if (op - entry) * d > 0: entry = op
                stop, tgt = entry - d * risk, entry + d * 2 * risk
                for w in range(u, n):
                    if (l[w] <= stop) if d == 1 else (h[w] + sp[w] >= stop): return (idx[u], idx[w], d * (stop - entry) - 0.1)
                    if w > u and ((h[w] >= tgt) if d == 1 else (l[w] + sp[w] <= tgt)): return (idx[u], idx[w], abs(tgt - entry) - 0.1)
                return None
    return None

def build(lo=30, cap=None):
    out = []
    for x in O.B:
        t, p, fi, d, e, T, ex = x
        if p >= 0 or not (DS.S <= str(ex) < DS.E): continue
        r = reentry(fi, d, pd.Timestamp(ex), lo, cap)
        if r: out.append((pd.Timestamp(r[0]), pd.Timestamp(r[1]), float(r[2])))
    return sorted(q for q in out if DS.S <= str(q[0]) < DS.E)

def stats(X):
    s = pd.Series([q[2] for q in X], index=[q[1] for q in X]).sort_index()
    d = s.groupby(s.index.normalize()).sum().reindex(DS.DAYS, fill_value=0); w = d.resample('W-FRI').sum()
    eq = s.cumsum().to_numpy(); mb = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
    return dict(Profit=round(s.sum()), Trades=len(s), Win=round(100 * (s > 0).mean()), MaxDD=round(mb), GreenW=int((w > 0).sum()),
                RedW=int((w < 0).sum()), BestW=round(w.max()), WorstW=round(w.min()), WorstD=round(d.min()),
                months=d.resample('ME').sum().round().astype(int).tolist())

if __name__ == '__main__':
    base = BH.build(); kept = R.kept(base)
    print(DS.Y, 'Robust+', stats(kept), flush=True)
    for lo, cap in ((30, None), (30, 15), (25, None), (35, None)):
        X = build(lo, cap)
        print(DS.Y, f'M5 RSI {lo} cap{cap}', 'ALONE', stats(X), flush=True)
        print(DS.Y, f'M5 RSI {lo} cap{cap}', 'IN DAY RULE', {k: v for k, v in stats(R.kept(sorted(base + X))).items() if k != 'months'}, flush=True)
        print(DS.Y, f'M5 RSI {lo} cap{cap}', 'OWN ENGINE', {k: v for k, v in stats(kept + X).items() if k != 'months'}, flush=True)
