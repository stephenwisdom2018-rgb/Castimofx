"""Owner 26 Dec: 'have you tried the range?' Where in the range is each entry? (final version trades, max 5, confirm +$1)
Ranges known at the entry: last 4h, last 24h, previous day, today so far (since 00:00). Position 0 = at the range low,
1 = at the range high, seen from OUR side (a buy at the low = 0, a sell at the high = 0). PF per bucket; then filters."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.hedge_ideas as HI
T0, p, take = HI.T0, HI.p, HI.take; m = HI.BT.m
K = T0[take].reset_index(drop=True); K['pnl'] = p[take]
hh, ll = m.h, m.l
def rng(w):
    return hh.rolling(w).max().shift(1), ll.rolling(w).min().shift(1)
R = {'4h': rng('4h'), '24h': rng('24h')}
dH = hh.groupby(hh.index.normalize()).max(); dL = ll.groupby(ll.index.normalize()).min()
R['prev day'] = (dH.shift(1).reindex(m.index, method='ffill'), dL.shift(1).reindex(m.index, method='ffill'))
R['today'] = (hh.groupby(hh.index.normalize()).cummax().shift(1), ll.groupby(ll.index.normalize()).cummin().shift(1))
def pf(s): return round(s[s > 0].sum() / -s[s < 0].sum(), 2)
for name, (H, Lw) in R.items():
    Hv, Lv = H.reindex(K.t).to_numpy(), Lw.reindex(K.t).to_numpy(); w = Hv - Lv
    pos = np.where(K.d == 1, (K.e - Lv) / w, (Hv - K.e) / w)
    K[f'pos_{name}'] = pos; K[f'w_{name}'] = w
    b = pd.cut(pos, [-9, 0, 0.25, 0.5, 0.75, 1, 9], labels=['below range', '0-25% (good side)', '25-50%', '50-75%', '75-100% (far side)', 'beyond range'])
    g = K.groupby(b, observed=True).pnl
    print(f'--- {name} range: position of entry from our side'); print(pd.DataFrame({'n': g.size(), 'net': g.sum().round(), 'win%': g.apply(lambda s: round(100 * (s > 0).mean())), 'PF': g.apply(pf)}).to_string())
    g2 = K.groupby(pd.qcut(w, 4), observed=True).pnl
    print(f'    by {name} range width:', [(str(k), int(v.size), round(v.sum()), pf(v)) for k, v in g2])
K.to_csv('research/range_filter_2026.csv', index=False)

def filtered(lo=0.25, hi=0.75, which='prev day'):
    """skip entries whose position in the range is between lo and hi (before the max-5 filter)."""
    import research.late_entry as L
    H, Lw = R[which]; Hv, Lv = H.reindex(T0.t).to_numpy(), Lw.reindex(T0.t).to_numpy(); w = Hv - Lv
    pos = np.where(T0.d == 1, (T0.e - Lv) / w, (Hv - T0.e) / w)
    P, tk = L.apply(X=1); tk = tk & ~((pos > lo) & (pos < hi))
    L.T = T0; return L.score(P, tk)
if __name__ == '__main__':
    import research.late_entry as L
    print('now:', L.score(*L.apply(X=1)))
    for which in ('prev day', 'today', '24h'):
        for lo, hi in ((0.25, 0.75), (0.25, 0.5), (0.3, 0.7), (0.4, 0.6)):
            print(f'skip middle of {which} range {lo}-{hi}:', filtered(lo, hi, which), flush=True)
# RESULTS 26 Dec (0.01, final version): the bot wins most at the FAR side of the range (breakouts), worst in the MIDDLE of
#   the previous day's range (25-75%: PF 1.20-1.23). Skip prev-day middle 25-50%: +11,311 PF 1.77 drop 279, $300 any-day
#   0 blown, lowest $80 (now $20). Skip 25-75%: +10,261 PF 1.92 gross loss -37% drop 281, $300 lowest $106, 0 under $100.
#   2026 only - needs a 2025 check before the EA.
