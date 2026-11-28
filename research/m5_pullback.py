"""Owner (28 Nov): in a buy trend, when a pullback takes RSI 14 on M5 down to 32 (68 for sells) the pullback is done and a
buy structure follows, stop-out or not. On M1 from that moment:
  A  'ghi'  : G = lowest low since the M5 RSI hit (moves if price goes lower), H = next 3-candle high, I = 3-candle low
              above G, BUY the break of H.
  B  'sweep': first wait for price to sweep (break) the most recent 3-candle high; the high made after that is H,
              then I (3-candle low above G), BUY the break of H.
Stop $1 below G (min $5; optional cap $15), target 2x risk, within 8 h of the RSI hit, one trade at a time, filters on.
Trend: none / M5 SMA 200 rising / M5 close above SMA 200 (at the RSI hit). Sells mirror. Own engine, 0.01.
Arg: 2026 or 2025."""
import sys, itertools
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.day_stop as DS, research.day_stop_report as R, research.reentry_v2 as RV, research.more_trades as M
import research.basket_hedge as BH, research.m5_rsi_reentry as MR5
from research.zone_multi import MAX_SLIP

TR = []                                         # M5 trend known at each M1 bar: (rising SMA200, close above SMA200)
for df, *_ in RV.prep:
    c5 = df.close.resample('5min').last().dropna(); s = c5.rolling(200).mean()
    rise = np.sign(s - s.shift(12)); above = np.sign(c5 - s)
    sh = lambda x: pd.Series(x.to_numpy(), index=c5.index + pd.Timedelta(minutes=4)).reindex(df.index, method='ffill').to_numpy()
    TR.append((sh(rise), sh(above)))

def events(fi, lo=32):
    r5 = MR5.R5[fi]; out = []
    for v in range(1, len(r5)):
        if r5[v] <= lo < r5[v - 1]: out.append((v, 1))
        if r5[v] >= 100 - lo > r5[v - 1]: out.append((v, -1))
    return out

def trades(way, trend, cap=None, lo=32, hours=8, rr=2, back=240):
    """rr = target in x risk, or 'top' = back to the highest high of the `back` bars before the RSI hit (min 1R)."""
    out = []
    for fi in range(len(RV.prep)):
        df, sp = RV.prep[fi][0], RV.prep[fi][1]; o, h, l = df.open.to_numpy(), df.high.to_numpy(), df.low.to_numpy()
        idx = df.index; n = len(h); busy = -1
        for t0, d in events(fi, lo):
            if t0 <= busy or not (DS.S <= str(idx[t0]) < DS.E): continue
            if trend == 'rise' and TR[fi][0][t0] != d: continue
            if trend == 'above' and TR[fi][1][t0] != d: continue
            end = min(n - 4, t0 + hours * 60); G = Gi = None; H = None; I_ok = False
            swept = way == 'ghi'; recent = None; res = None
            for v in range(t0, end):
                ext = l[v] if d == 1 else h[v]
                if G is None or ((ext < G) if d == 1 else (ext > G)):
                    G, Gi, H, I_ok = ext, v, None, False
                    if way == 'sweep': swept = False
                p = v - 3
                if p >= 3:
                    ph = h[p] == h[p-3:p+4].max(); pl = l[p] == l[p-3:p+4].min()
                    top, bot = (ph, pl) if d == 1 else (pl, ph)
                    tp_, bp_ = (h[p], l[p]) if d == 1 else (l[p], h[p])
                    if not swept:
                        if top and p < Gi: recent = tp_                         # last high before the low
                        if top and p >= Gi and recent is None: recent = tp_
                    elif p > Gi:
                        if top: H, I_ok = tp_, False
                        if bot and H is not None and ((bp_ > G) if d == 1 else (bp_ < G)): I_ok = True
                if not swept and recent is not None and ((h[v] > recent) if d == 1 else (l[v] < recent)):
                    swept = True; Gi = v                                         # structure shift: H forms after this
                    continue
                if swept and H is not None and I_ok and v + 1 < n:
                    u = v + 1
                    if (h[u] > H) if d == 1 else (l[u] < H):
                        if not M.keep(fi, idx[u], d): break
                        entry = H + (sp[u] if d == 1 else 0); op = o[u] + (sp[u] if d == 1 else 0)
                        risk = max(abs(entry - G) + 1, 5)
                        if (cap and risk > cap) or (op - entry) * d > MAX_SLIP * risk: break
                        if (op - entry) * d > 0: entry = op
                        if rr == 'top':
                            top = h[max(0, t0 - back):t0].max() if d == 1 else l[max(0, t0 - back):t0].min()
                            tgt = top if (top - entry) * d >= risk else entry + d * risk
                        else: tgt = entry + d * rr * risk
                        stop = entry - d * risk
                        for w in range(u, n):
                            if (l[w] <= stop) if d == 1 else (h[w] + sp[w] >= stop): res = (idx[u], idx[w], d * (stop - entry) - 0.1); busy = w; break
                            if w > u and ((h[w] >= tgt) if d == 1 else (l[w] + sp[w] <= tgt)): res = (idx[u], idx[w], abs(tgt - entry) - 0.1); busy = w; break
                        break
            if res: out.append((pd.Timestamp(res[0]), pd.Timestamp(res[1]), float(res[2])))
    return sorted(out)

if __name__ == '__main__':
    kept = R.kept(BH.build())
    print(DS.Y, 'Robust+', MR5.stats(kept), flush=True)
    grid = [(w, t, c, 2) for w, t, c in itertools.product(('ghi', 'sweep'), ('none', 'rise', 'above'), (None, 15))]
    if len(sys.argv) > 1 and '--tp' in open('/proc/self/cmdline').read():
        grid = [('ghi', 'none', c, rr) for c in (15, 20) for rr in (2, 3, 4, 5, 6, 'top')]
    for way, trend, cap, rr in grid:
        X = trades(way, trend, cap, rr=rr)
        a = MR5.stats(X) if X else {}
        b = MR5.stats(kept + X)
        print(DS.Y, way, trend, f'cap{cap}', f'tp{rr}', 'ALONE', a, 'TOGETHER', {k: b[k] for k in ('Profit', 'MaxDD')}, flush=True)
