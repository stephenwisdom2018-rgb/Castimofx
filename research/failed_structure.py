"""Owner (28 Nov): FAILED STRUCTURE. Buy structure A-F, sweep -> G, H forms, but instead of a small I price passes G
(the bot drops the setup). The failed pattern should move the OTHER way a few dollars. Three ways (sells for a failed
buy, buys for a failed sell):
  now   : sell at once at G (the bar that passes it)
  pull  : after passing G, wait for a small pullback (3-candle high within 4 h), sell when price breaks back through the
          low made since G; stop $1 beyond the pullback high
  rsi   : after passing G, the pullback reaches RSI 68 (32 for buys) and RSI falls back below 50 (within 4 h): sell
Targets $5 / $10 / $15; stops: $1 beyond H (now) or the pullback high (pull, rsi), min $5, capped at $10 or $15.
Filters (RSI side, hours, consolidation) on the new trade; one trade at a time; spread + $0.10 commission; 0.01.
Own engine (not in the day rule), like the leg trades. Arg: 2026 or 2025."""
import sys, itertools
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.reentry_v2 as RV, research.more_trades as M, research.day_stop as DS
from research.zone_multi import KW
from castimofx.sweep import find_signals, rsi

EV = []
for fi, (df, sp, *_) in enumerate(RV.prep):
    f = []; find_signals(df, **KW, failed=f); EV += [(fi,) + x for x in f]

def trades(way, tp, cap, win=240, filt=True):
    out = []; busy = {}
    for fi, d, H, G, t, F in sorted(EV, key=lambda x: (x[0], x[4])):
        df, sp = RV.prep[fi][0], RV.prep[fi][1]
        o, h, l = df.open.to_numpy(), df.high.to_numpy(), df.low.to_numpy(); idx = df.index; n = len(h)
        r = RV.prep[fi][2].to_numpy(); td = -d
        if t <= busy.get(fi, -1): continue
        if way == 'now':
            u = t; lvl = G
            op = o[u]
            e = (min(op, lvl) if td == -1 else max(op, lvl)) + (sp[u] if td == 1 else 0)
            ext = H
        else:
            end = min(n - 4, t + win); u = None
            if way == 'pull':
                lo_since = l[t] if td == -1 else h[t]
                for v in range(t + 1, end):
                    p = v - 3                          # pivot bar, confirmed at v
                    if p > t and ((h[p] == h[p-3:p+4].max()) if td == -1 else (l[p] == l[p-3:p+4].min())):
                        ext = h[p] if td == -1 else l[p]
                        lvl = l[t:p + 1].min() if td == -1 else h[t:p + 1].max()
                        for w in range(v, end):
                            if (l[w] < lvl) if td == -1 else (h[w] > lvl): u = w; break
                        break
                if u is None: continue
                op = o[u]; e = (min(op, lvl) if td == -1 else max(op, lvl)) + (sp[u] if td == 1 else 0)
            else:  # rsi
                hot = False                            # pullback reaches RSI 68, then RSI falls back below 50
                for v in range(t + 1, end):
                    if (r[v] >= 68) if td == -1 else (r[v] <= 32): hot = True
                    elif hot and ((r[v] <= 50) if td == -1 else (r[v] >= 50)): u = v + 1; break
                if u is None or u >= n: continue
                ext = h[t:u].max() if td == -1 else l[t:u].min()
                e = o[u] + (sp[u] if td == 1 else 0)
        if filt and not M.keep(fi, idx[u], td): continue
        risk = min(max(abs(ext - e) + 1, 5), cap)
        stop, tgt = e - td * risk, e + td * tp
        for v in range(u, n):
            if (l[v] <= stop) if td == 1 else (h[v] + sp[v] >= stop): out.append((idx[u], idx[v], -risk - 0.1)); busy[fi] = v; break
            if v > u and ((h[v] >= tgt) if td == 1 else (l[v] + sp[v] <= tgt)): out.append((idx[u], idx[v], tp - 0.1)); busy[fi] = v; break
    return sorted(q for q in out if DS.S <= str(q[0]) < DS.E)

def rep(L):
    s = pd.Series([q[2] for q in L], index=[q[1] for q in L]).sort_index()
    if not len(s): return {}
    d = s.groupby(s.index.normalize()).sum().reindex(DS.DAYS, fill_value=0); w = d.resample('W-FRI').sum()
    eq = s.cumsum().to_numpy(); mb = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
    return dict(Profit=round(s.sum()), Trades=len(s), Win=round(100 * (s > 0).mean()), MaxDD=round(mb), GreenW=int((w > 0).sum()),
                RedW=int((w < 0).sum()), WorstW=round(w.min()), months=d.resample('ME').sum().round().astype(int).tolist())

if __name__ == '__main__':
    print(DS.Y, 'failed structures', sum(1 for x in EV), flush=True)
    for way, tp, cap, filt in itertools.product(('now', 'pull', 'rsi'), (5, 10, 15), (10, 15), (True, False)):
        print(DS.Y, way, f'tp{tp} cap{cap}', 'filters' if filt else 'no-filters', rep(trades(way, tp, cap, filt=filt)), flush=True)
