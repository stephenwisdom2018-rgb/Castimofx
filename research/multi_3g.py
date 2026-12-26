"""Owner 26 Dec: the one_trade_3g idea with MAX 5 trades open instead of one. Every plan signal (confirm +$1) starts its
own cycle: first trade TP/SL, after a stop re-enter on 3 candles of our colour (TF min) with TP2/SL; an opposite plan
signal closes the cycle's trade (and stops the cycle). Max 5 trades open at once (later trades skipped). 0.01."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.one_trade_3g as O
def run(D, TF=15, R=1, TP1=20, TP2=20, SL=20, cap=5):
    """TP1/TP2 = 'plan' -> the signal's own target distance; SL = 'plan' -> the signal's own stop distance."""
    m, mt, o, h, l, c, sp, sb, sd, se, std, srk = D; n = len(mt)
    g = m[['o', 'c']].resample(f'{TF}min').agg({'o': 'first', 'c': 'last'}).dropna()
    col = np.sign(g.c - g.o).to_numpy(); gend = mt.searchsorted(g.index + pd.Timedelta(minutes=TF)) - 1
    up3 = (col == 1) & (np.roll(col, 1) == 1) & (np.roll(col, 2) == 1); dn3 = (col == -1) & (np.roll(col, 1) == -1) & (np.roll(col, 2) == -1)
    opp_next = {}
    def first_opp(k, x):
        jo = int(np.searchsorted(sb, k, 'right'))
        while jo < len(sb) and sd[jo] == x: jo += 1
        return sb[jo] if jo < len(sb) else n
    def trade(k, x, e, tp, sl):
        lim = first_opp(k, x); a = k + 1; tg, st = e + x * tp, e - x * sl
        hs = np.nonzero(l[a:lim] <= st)[0] if x == 1 else np.nonzero(h[a:lim] + sp[a:lim] >= st)[0]
        ht = np.nonzero(h[a:lim] >= tg)[0] if x == 1 else np.nonzero(l[a:lim] + sp[a:lim] <= tg)[0]
        si = hs[0] if len(hs) else 10**12; ti = ht[0] if len(ht) else 10**12
        if si <= ti and si < 10**12: return a + si, -sl - 0.1, 'sl'
        if ti < 10**12: return a + ti, tp - 0.1, 'tp'
        if lim >= n: return n - 1, (c[n - 1] - e) * x, 'end'
        return lim, (c[lim] - (sp[lim] if x == 1 else 0) - e) * x - 0.1, 'opp'
    cycles = []
    for k, x, e, td, rk in zip(sb, sd, se, std, srk):
        t1 = td if TP1 == 'plan' else TP1; t2 = td if TP2 == 'plan' else TP2; sl = rk if SL == 'plan' else SL
        T = []; ex, p, why = trade(k, x, e, t1, sl); T.append((k, ex, p)); r = 0
        while why == 'sl' and r < R:
            gi = np.searchsorted(gend, ex, 'right'); ok = np.nonzero((up3 if x == 1 else dn3)[gi + 2:])[0]
            if not len(ok): break
            kk = gend[gi + 2 + ok[0]]
            if first_opp(ex, x) <= kk: break
            e2 = c[kk] + (sp[kk] if x == 1 else 0); r += 1; ex, p, why = trade(kk, x, e2, t2, sl); T.append((kk, ex, p))
        cycles.append(T)
    ev = sorted([(t[0], ci, si) for ci, T in enumerate(cycles) for si, t in enumerate(T)])
    openx = []; kept_first = set(); out = []
    for k, ci, si in ev:
        if si > 0 and ci not in kept_first: continue
        openx = [z for z in openx if z > k]
        if len(openx) >= cap: continue
        t = cycles[ci][si]; openx.append(t[1]); out.append((mt[t[1]], t[2]))
        if si == 0: kept_first.add(ci)
    s = pd.Series([z[1] for z in out], index=[z[0] for z in out]).sort_index(); eq = s.cumsum().to_numpy()
    dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max(); mo = s.groupby(s.index.to_period('M')).sum(); Dd = s.groupby(s.index.normalize()).sum()
    return dict(year=round(s.sum()), trades=len(s), win=round(100 * (s > 0).mean()), PF=round(s[s > 0].sum() / -s[s < 0].sum(), 2), drop=round(dd), safe=round(1.5 * dd),
                worst_day=round(Dd.min()), red_months=int((mo < 0).sum())), mo
if __name__ == '__main__':
    for YR in ('2026', '2025'):
        D = O.prep(YR); print('=====', YR, flush=True)
        for SL in (20, 'plan'):
            for TF in (15, 5, 1):
                r, mo = run(D, TF=TF, TP1='plan', TP2='plan', SL=SL); print(f'max 5, plan TP, SL {SL}, re-entry 3 candles M{TF}:', r, flush=True)
                if TF == 15: print('   months:', ' '.join(f'{k.strftime("%b")} {v:+.0f}' for k, v in mo.items()))
            r, mo = run(D, TF=15, R=0, TP1='plan', SL=SL); print(f'max 5, plan TP, SL {SL}, NO re-entry:', r, flush=True)
# RESULTS 26 Dec (0.01, max 5): 2026 best TP20 M15 +1,585 drop 980 (safe 1,469), 4 red months; others +619..+1,393, drops 857-993. 2025 +362..+827, drops 452-920. REJECTED.
# PLAN TP (26 Dec, max 5): 2026 SL 20 +3,108..+3,955 drops 854-1,301; SL plan + re-entry M15 +5,281 drop 772; SL plan NO re-entry +5,420 drop 535 (the opposite-close rule costs most: plan +11,993 keeps both sides). 2025 best +1,009. REJECTED.
