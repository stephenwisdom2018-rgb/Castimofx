"""Owner 24 Dec: consistent profit with small losses on client accounts. On the corrected 2026 MIX list (to 23 Dec), at 0.01:
engine subsets and a max-open-trades cap -> year profit, biggest closed drop, green months."""
import numpy as np, pandas as pd
a = pd.read_csv('research/mix_list_2026_dec_main.csv', parse_dates=['t', 'x']).rename(columns={'x': 'out'})
b = pd.read_csv('research/mix_list_2026_dec_m5.csv', parse_dates=['t', 'out']); b['eng'] = 'm5'
T = pd.concat([a[['eng', 't', 'out', 'pnl']], b[['eng', 't', 'out', 'pnl']]]).sort_values('t').reset_index(drop=True)
def run(engs, cap):
    X = T[T.eng.isin(engs)]; open_ = []; keep = []
    for r in X.itertuples():
        open_ = [o for o in open_ if o > r.t]
        if len(open_) < cap: open_.append(r.out); keep.append(r.Index)
    K = X.loc[keep].sort_values('out'); eq = K.pnl.cumsum().to_numpy(); dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()
    mo = K.groupby(K.out.dt.to_period('M')).pnl.sum()
    return K.pnl.sum(), dd, (mo > 0).sum(), len(mo), mo.min()
for name, engs in (('all (Ladder B full)', ['main', 'legs', 'g3', 'chain', 'm5']), ('main + m5', ['main', 'm5']), ('main + legs + m5', ['main', 'legs', 'm5']),
                   ('main only', ['main']), ('m5 + legs', ['m5', 'legs']), ('m5 only', ['m5'])):
    for cap in (99, 5, 3, 1):
        p, dd, g, n, worst = run(engs, cap)
        print(f"{name:22} max open {cap:2} | year {p:+7.0f} | drop {dd:5.0f} | year/drop {p / dd:4.1f} | green {g}/{n} | worst month {worst:+.0f}")
# 24 Dec results (0.01): full Ladder B +14,206 drop 639; MAX 5 OPEN +12,915 drop 420 (12/12 green, worst month +144) = best ratio;
#   main only max 3 +6,270 drop 267. Any-day starts with max 5 open (ladder_b_check.py CAP=5): $100 83/253 blown, $200 29,
#   $300 12, $500 2 (no cap: 97/40/29/15). Cap 3/2 no better for blown starts.
# Month by month 0.01, max 5 open: 1307/1816/1482/1076/946/940/1195/871/1296/144/1427/416 (drops 128-420); fresh $500/month: 0 blown, Sep lowest $57.
# Losses (max 5 open, 2026 0.01): legs = 46% of gross loss (-15,100), PF 1.10, net only +1,503 from 3,981 trades. Without legs: +11,618, PF 1.62, 8.8 trades/day, drop 422, 12/12 green (worst +230).
# BUG CHECK (24 Dec, no legs + max 5): (1) E-A zone stacked copies: same trade up to 7x at once, 579 copies = +$2,275
#   (EA opens them too: each zone is its own); without copies +$10,080. (2) data spread median $0.08 (low vs live):
#   +$0.20/trade -> +$11,168. (3) stop gaps not charged in M5/3-green/chain sims: M5 only -$40/yr (11 stops).
#   (4) max-5 cap applied on a fixed list: 545 trades skipped but their re-entries still counted. (5) closed trades only:
#   floating not in lowest/blown. (6) 3-green has no stop cap: losses to -$107 at 0.01 (4 over $50). Worst case
#   (no copies + spread) +$9,644, drop $444, 12/12 green.
# MIDNIGHT CLOSE (24 Dec, owner idea; research/mix_list_mid.py, no legs, max 5): every trade closed at the last bar of
#   its day -> 2026 +$7,466 (normal +$11,509), drop $378, worst day -$143, PF 1.41, 12/12 green (Sep +$143).
#   Fresh $300/month: 0 blown (Aug lowest $47); any-day $300: 8/253 blown.
