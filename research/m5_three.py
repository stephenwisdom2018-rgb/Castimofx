"""Owner (28 Nov): M5 RSI 14 reaches 30 (or 32) = pullback done. Then on M5: 3 green candles in a row (each bullish and
closing higher) at the SMA 10 (ma='above': all 3 close above SMA 10; ma='cross': the first one opens below SMA 10 and
the 3rd closes above it), or 1 big bullish engulfing M5 candle (body >= 1.5x the previous body, closes above SMA 10).
Then on M1: while going up RSI 14 reaches 68 (or 70); then price comes back and sweeps those candles (breaks the
lowest low of the pattern). From the sweep: G = lowest low (moves), H, I above G, BUY the H break (stop $1 below G,
min $5, optional cap). Target rr x risk. Sells mirror (RSI 70/68 on M5, 3 red candles, M1 RSI 32/30). Pattern within
8 h of the M5 RSI hit, sweep within 24 h, entry within 8 h of the sweep. Filters on, one trade at a time, own engine,
0.01. Arg: 2026 or 2025."""
import sys, itertools
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.day_stop as DS, research.day_stop_report as R, research.reentry_v2 as RV
import research.basket_hedge as BH, research.m5_rsi_reentry as MR5, research.m5_chain as C
from castimofx.sweep import rsi

P5 = []
for df, *_ in RV.prep:
    b = df.resample('5min').agg(dict(open='first', high='max', low='min', close='last')).dropna()
    o, h, l, c = (b[k].to_numpy(float) for k in ('open', 'high', 'low', 'close'))
    r5 = rsi(c); ma = b.close.rolling(10).mean().to_numpy()
    m1 = df.index.searchsorted(b.index + pd.Timedelta(minutes=4), side='right') - 1   # M1 bar where the M5 bar is known
    r1 = rsi(df.close.to_numpy(float))
    P5.append((o, h, l, c, r5, ma, m1, r1))

def pattern(fi, d, k, pat, mode):
    """M5 bar k completes the pattern? Returns the pattern's extreme (lowest low for buys) or None."""
    o, h, l, c, r5, ma, *_ = P5[fi]
    if k < 3 or np.isnan(ma[k]): return None
    if pat in ('3g', 'both'):
        a = range(k - 2, k + 1)
        ok = all((c[i] > o[i]) if d == 1 else (c[i] < o[i]) for i in a) and \
             ((c[k-1] > c[k-2] and c[k] > c[k-1]) if d == 1 else (c[k-1] < c[k-2] and c[k] < c[k-1]))
        if ok:
            if mode == 'above': ok = all((c[i] > ma[i]) if d == 1 else (c[i] < ma[i]) for i in a)
            else: ok = ((o[k-2] < ma[k-2]) if d == 1 else (o[k-2] > ma[k-2])) and ((c[k] > ma[k]) if d == 1 else (c[k] < ma[k]))
        if ok: return min(l[k-2:k+1]) if d == 1 else max(h[k-2:k+1])
    if pat in ('eng', 'both'):
        body, pb = abs(c[k] - o[k]), abs(c[k-1] - o[k-1])
        ok = ((c[k] > o[k] and c[k-1] < o[k-1] and c[k] >= o[k-1] and o[k] <= c[k-1] and c[k] > ma[k]) if d == 1 else
              (c[k] < o[k] and c[k-1] > o[k-1] and c[k] <= o[k-1] and o[k] >= c[k-1] and c[k] < ma[k])) and body >= 1.5 * max(pb, 0.3)
        if ok: return min(l[k-1:k+1]) if d == 1 else max(h[k-1:k+1])
    return None

def trades(lo=30, pat='3g', mode='above', r1hot=68, rr=3, cap=15, need_hot=True, re=0, rr_re=5, retry=False, overlap=False):
    """re: re-entries after a stop (new G-H-I from the stop, target rr_re). retry: if a pattern fails (swept before the
    M1 RSI push) look for the next pattern. overlap: allow trades of different setups at the same time."""
    out = []
    for fi in range(len(RV.prep)):
        df = RV.prep[fi][0]; h, l = df.high.to_numpy(), df.low.to_numpy(); idx = df.index; n = len(h)
        o5, h5, l5, c5, r5, ma, m1, r1 = P5[fi]; busy = -1; used = set()   # one trade per entry bar
        for j in range(1, len(r5)):
            if r5[j] <= lo < r5[j - 1]: d = 1
            elif r5[j] >= 100 - lo > r5[j - 1]: d = -1
            else: continue
            if m1[j] <= busy or not (DS.S <= str(idx[m1[j]]) < DS.E): continue
            k0 = j + 1; sw = None
            while k0 < min(len(r5), j + 97) and sw is None:
                Z = k = None
                for kk in range(k0, min(len(r5), j + 97)):
                    Z = pattern(fi, d, kk, pat, mode)
                    if Z is not None: k = kk; break
                if Z is None: break
                s = m1[k] + 1; hot = not need_hot; fail = None
                for v in range(s, min(n - 4, s + 1440)):
                    if (l[v] < Z) if d == 1 else (h[v] > Z):
                        if hot: sw = v
                        else: fail = v
                        break
                    if not hot and ((r1[v] >= r1hot) if d == 1 else (r1[v] <= 100 - r1hot)): hot = True
                if sw is None and not (retry and fail is not None): break
                if sw is None: k0 = int(np.searchsorted(m1, fail)) + 1
            if sw is None: continue
            e = C.find_entry(fi, d, sw, min(n - 4, sw + 480), cap)
            if not e: continue
            u, entry, risk = e
            if u in used: continue
            used.add(u)
            w, p = C.run_trade(fi, d, u, entry, risk, entry + d * rr * risk)
            out.append((pd.Timestamp(idx[u]), pd.Timestamp(idx[w]), float(p))); busy = -1 if overlap else w; q = 0
            while p < 0 and q < re:
                e = C.find_entry(fi, d, w + 1, min(n - 4, w + 481), cap)
                if not e: break
                u, entry, risk = e
                if u in used: break
                used.add(u)
                w, p = C.run_trade(fi, d, u, entry, risk, entry + d * rr_re * risk); q += 1
                out.append((pd.Timestamp(idx[u]), pd.Timestamp(idx[w]), float(p)))
                if not overlap: busy = w
    return sorted(q for q in out if DS.S <= str(q[0]) < DS.E)

if __name__ == '__main__':
    kept = R.kept(BH.build())
    for lo, pat, mode, hot, rr, cap in itertools.product((30, 32), ('3g', 'eng', 'both'), ('above', 'cross'), (68, 70), (2, 3, 5), (15, None)):
        if pat == 'eng' and mode == 'cross': continue
        X = trades(lo, pat, mode, hot, rr, cap); tag = f'rsi{lo} {pat} {mode} hot{hot} rr{rr} cap{cap}'
        if not X: print(DS.Y, tag, 'none', flush=True); continue
        a = MR5.stats(X); b = MR5.stats(kept + X)
        print(DS.Y, tag, 'ALONE', {k: a[k] for k in ('Profit', 'Trades', 'Win', 'MaxDD', 'GreenW', 'RedW', 'BestW', 'WorstW', 'WorstD')},
              'TOGETHER', {k: b[k] for k in ('Profit', 'MaxDD')}, 'M', a['months'], flush=True)
