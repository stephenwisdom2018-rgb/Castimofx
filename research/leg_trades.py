"""Owner (28 Nov): trade the pattern WHILE it forms. Buy staircase: lows A < C < E, highs B < D < F. Once a higher low is
confirmed (low2 > low1 with a high between), the next leg should go up toward / past that high: BUY at the bar the low
is confirmed, small target. Sells mirror (lower high confirmed -> sell). Swings: RSI 68/32 (the bot's swings) or
3-candle pivots (faster). Need 1 step (A<C) or 2 steps (A<C<E and B<D) of staircase. Target $5/$10/$15 or the last
high; stop $1 beyond the new low (min $5) or that stop capped at $10. Filters (RSI side, hours, consolidation) on.
Real fills (enter at the next bar open + spread), one leg trade at a time. Added to Robust+ with the day rule. 0.01.
Arg: 2026 or 2025."""
import sys, itertools
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import numpy as np, pandas as pd
import research.day_stop as DS, research.reentry_v2 as RV, research.more_trades as M, research.basket_hedge as BH
from castimofx.sweep import rsi_swings, rsi, Swing

def swings(fi, kind):
    df = RV.prep[fi][0]; h, l = df.high.to_numpy(), df.low.to_numpy()
    if kind == 'rsi':
        return rsi_swings(h, l, rsi(df.close.to_numpy(float)), 68, 32, True)
    sw = []; last = None
    for i in range(3, len(h) - 3):          # alternating 3-candle pivots (keep the more extreme of repeats)
        for k, p in (('H', h[i]), ('L', l[i])):
            if (k == 'H' and p == h[i-3:i+4].max()) or (k == 'L' and p == l[i-3:i+4].min()):
                s = Swing(k, p, i, i + 3)
                if sw and sw[-1].kind == k:
                    if (k == 'H' and p > sw[-1].price) or (k == 'L' and p < sw[-1].price): sw[-1] = s
                else: sw.append(s)
    return sw

def keepf(fi, t, d, flt):
    """flt 'all' = the bot's filters; 'nohours' = no time rules (RSI side + consolidation only); 'rsi' = RSI side only."""
    if flt == 'all': return M.keep(fi, t, d)
    f = M.FEAT[fi].loc[t]
    if not ((f.rsi >= 50) if d == 1 else (f.rsi <= 50)): return False
    if flt == 'nohours' and (f.rng60 < 0.6 or 25 < f.adx <= 35): return False
    return True

def legs(fi, kind, steps, tp, cap, flt='all'):
    """CAUSAL (28 Nov fix): pivots in the order they are confirmed; the swing list is only what was known at that bar.
    (The first version built the final list first, which dropped lows that were LATER undercut: look-ahead.)"""
    df, sp = RV.prep[fi][0], RV.prep[fi][1]; o, h, l = df.open.to_numpy(), df.high.to_numpy(), df.low.to_numpy()
    idx = df.index; n = len(h); out = []; busy = -1
    if kind == 'rsi': ev = sorted(swings(fi, kind), key=lambda s: s.confirmed)
    else:
        ev = []
        for i in range(3, n - 3):
            if h[i] == h[i-3:i+4].max(): ev.append(Swing('H', h[i], i, i + 3))
            if l[i] == l[i-3:i+4].min(): ev.append(Swing('L', l[i], i, i + 3))
        ev.sort(key=lambda s: (s.confirmed, 0 if s.kind == 'H' else 1))
    sw = []
    for s in ev:
        if sw and sw[-1].kind == s.kind:
            if (s.kind == 'H' and s.price > sw[-1].price) or (s.kind == 'L' and s.price < sw[-1].price): sw[-1] = s
            else: continue
        else: sw.append(s)
        j = len(sw) - 1
        if j < 2 * steps: continue
        d = 1 if s.kind == 'L' else -1
        same = [sw[j - 2 * k] for k in range(steps + 1)]; opp = [sw[j - 2 * k - 1] for k in range(steps)]
        if not all((same[k].price - same[k + 1].price) * d > 0 for k in range(steps)): continue
        if steps > 1 and not all((opp[k].price - opp[k + 1].price) * d > 0 for k in range(steps - 1)): continue
        u = s.confirmed + 1
        if u >= n or u <= busy or not keepf(fi, idx[u], d, flt): continue
        e = o[u] + (sp[u] if d == 1 else 0)
        risk = max(abs(e - s.price) + 1, 5)
        if cap and risk > cap: risk = cap
        tdist = (opp[0].price - e) * d if tp == 'high' else tp
        if tdist < 2: continue
        stop, tgt = e - d * risk, e + d * tdist
        for v in range(u, n):
            if (l[v] <= stop) if d == 1 else (h[v] + sp[v] >= stop): out.append((idx[u], idx[v], -risk - 0.1)); busy = v; break
            if v > u and ((h[v] >= tgt) if d == 1 else (l[v] + sp[v] <= tgt)): out.append((idx[u], idx[v], tdist - 0.1)); busy = v; break
    return out

if __name__ == '__main__':
    base = BH.build(); print(DS.Y, 'Robust+', BH.rep(base), flush=True)
    for kind, steps, tp, cap in itertools.product(('rsi', 'p3'), (1, 2), (5, 10, 15, 'high'), (None, 10)):
        L = []
        for fi in range(len(RV.prep)): L += legs(fi, kind, steps, tp, cap)
        L = sorted((pd.Timestamp(a), pd.Timestamp(b), float(p)) for a, b, p in L if DS.S <= str(a) < DS.E)
        s = pd.Series([q[2] for q in L])
        alone = dict(Trades=len(s), Profit=round(s.sum()), Win=round(100 * (s > 0).mean()) if len(s) else 0)
        r = BH.rep(sorted(base + L))
        print(DS.Y, f'{kind} steps{steps} tp{tp} cap{cap}', 'ALONE', alone, 'WITH', {k: r[k] for k in ('Profit', 'MinBal', 'WorstWk', 'Red')}, flush=True)

def separate(kind='p3', steps=1, tp=10, cap=10, flt='all'):
    """Leg trades as their own engine (not counted by the day rule); Robust+ keeps its day rule. Sum of both."""
    import research.day_stop_report as R
    base = R.kept(BH.build()); L = []
    for fi in range(len(RV.prep)): L += legs(fi, kind, steps, tp, cap, flt)
    L = [(pd.Timestamp(a), pd.Timestamp(b), float(p)) for a, b, p in L if DS.S <= str(a) < DS.E]
    out = {}
    for name, X in (('Robust+', base), ('legs alone', L), ('Robust+ & legs', base + L)):
        s = pd.Series([q[2] for q in X], index=[q[1] for q in X]).sort_index()
        d = s.groupby(s.index.normalize()).sum().reindex(DS.DAYS, fill_value=0); w = d.resample('W').sum(); mo = d.resample('ME').sum()
        eq = s.cumsum().to_numpy(); mb = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
        out[name] = dict(Profit=round(s.sum()), Trades=len(s), Win=round(100 * (s > 0).mean()), MinBal=round(mb), BestDay=round(d.max()),
                         WorstDay=round(d.min()), BestWk=round(w.max()), WorstWk=round(w.min()), Green=round(100 * (d > 0).mean()),
                         Red=round(100 * (d < 0).mean()), months=mo.round().astype(int).tolist())
    return out
