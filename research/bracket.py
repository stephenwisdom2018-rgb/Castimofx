"""Owner (28 Nov): "when a pattern completes it is a trade; price decides which one to take" = BRACKET (one-cancels-other).
E-A zone pattern G (low), H (high), I (higher low): today a buy stop at H; if G breaks first the setup is dropped.
Bracket: also a sell stop at G. If G breaks first -> SELL at G, stop $1 beyond H (min $5), target 2x risk (sells mirror).
Same zone settings as Robust (40 per structure, 20 days), filters (RSI side, hours, consolidation) on the new trade.
Added on top of Robust+; day rule, quality hours, real fills, 0.01. Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.more_opps as O, research.day_stop as DS, research.day_stop_report as R, research.micro3_reentry as MR
import research.reentry_v2 as RV, research.more_trades as M, research.basket_hedge as BH
from research.zone_multi import KW, Swing, MAX_SLIP
from castimofx.sweep import find_signals

def bracket_trades(fi, max_per=40, mem_days=20):
    df, sp = RV.prep[fi][0], RV.prep[fi][1]
    h, l, o = df.high.to_numpy(), df.low.to_numpy(), df.open.to_numpy(); n = len(df); idx = df.index
    lv = []; find_signals(df, **KW, a_levels=lv)
    sw = []
    for i in range(3, n - 3):
        if h[i] == h[i-3:i+4].max(): sw.append(Swing('H', h[i], i, i + 3))
        if l[i] == l[i-3:i+4].min(): sw.append(Swing('L', l[i], i, i + 3))
    sw.sort(key=lambda x: x.confirmed); conf = np.array([x.confirmed for x in sw])
    out = []; used = set()
    for d, A, t0, E, F in lv:
        if A is None or E is None or (E - A) * d <= 0: continue
        depth = (E - A) * d; ok = lambda p: 0 < (E - p) * d < depth; lo = 'L' if d == 1 else 'H'
        end = t0 + mem_days * 1440; j = int(np.searchsorted(conf, t0, side='right'))
        G = H = None; I_ok = False; taken = 0
        while j < len(sw) and sw[j].confirmed < end and taken < max_per:
            x = sw[j]; j += 1
            if G is None:
                if x.kind == lo and ok(x.price): G = x.price
                continue
            if x.kind == lo:
                if (x.price < G) if d == 1 else (x.price > G):
                    G, H, I_ok = (x.price, None, False) if ok(x.price) else (None, None, False)
                    continue
                elif H is not None: I_ok = True
            else: H, I_ok = x.price, False
            if H is None or not I_ok: continue
            # pattern complete: which side breaks first?
            u = x.confirmed + 1; nxt = sw[j].confirmed if j < len(sw) else n
            while u < min(nxt, n, end):
                if (h[u] > H) if d == 1 else (l[u] < H): break                       # normal trade side (already in Robust)
                if (l[u] < G) if d == 1 else (h[u] > G):                             # G broke first: opposite trade
                    td = -d; key = (u, td)
                    if key in used or not M.keep(fi, idx[u], td): break
                    entry = G + (sp[u] if td == 1 else 0); risk = max(abs(H - entry) + 1, 5)
                    op = o[u] + (sp[u] if td == 1 else 0)
                    if (op - entry) * td > MAX_SLIP * risk: break
                    if (op - entry) * td > 0: entry = op
                    stop, tgt = entry - td * risk, entry + td * 2 * risk
                    for v in range(u, n):
                        if (l[v] <= stop) if td == 1 else (h[v] + sp[v] >= stop): out.append((idx[u], -risk if (op - entry) * td <= 0 else td * (stop - entry), idx[v])); break
                        if v > u and ((h[v] >= tgt) if td == 1 else (l[v] + sp[v] <= tgt)): out.append((idx[u], abs(tgt - entry), idx[v])); break
                    used.add(key); taken += 1
                    break
                u += 1
            G = H = None; I_ok = False                                               # one decision per pattern
    return out

if __name__ == '__main__':
    BR = []
    for fi in range(len(RV.prep)): BR += [(pd.Timestamp(a), pd.Timestamp(c), float(b)) for a, b, c in bracket_trades(fi)]
    BR = sorted(q for q in BR if DS.S <= str(q[0]) < DS.E)
    base = BH.build()
    s = pd.Series([q[2] for q in BR])
    print(DS.Y, 'bracket trades alone', dict(Trades=len(s), Profit=round(s.sum()), Win=round(100 * (s > 0).mean())), flush=True)
    print(DS.Y, 'Robust+', BH.rep(base), flush=True)
    print(DS.Y, 'Robust+ + bracket', BH.rep(sorted(base + BR)), flush=True)
