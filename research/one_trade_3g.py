"""Owner 26 Dec: ONE trade at a time on our plan's signals (confirm +$1). First trade TP $10, SL $20. If the stop is hit,
wait for 3 candles of our colour (3 green for a buy / 3 red for a sell; engulfing + 3 = also 3 of our colour) on TF minutes
and re-enter: TP $20, SL $20 (up to R re-entries). If an OPPOSITE plan signal confirms at any time, close the current trade
and start again the other way (first trade TP $10). Same-way signals during a trade are ignored. 0.01."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.owner_af_ideas as I
DATA = {'2025': 'data/XAUUSDb_M1_2025-01_2025-08.csv', '2026': 'data/XAUUSDb_M1_2025-12_2026-12.csv'}
def prep(YR):
    T = pd.read_csv(f'research/mix_mid_{YR}.csv', parse_dates=['t', 'out']).sort_values('t').reset_index(drop=True)
    m = I.load(DATA[YR]); mt = m.index; o, h, l, c, sp = (m[k].to_numpy() for k in ('o', 'h', 'l', 'c', 'sp'))
    S = []                                                       # confirmed signals: (bar, dir, entry)
    for r in T.itertuples():
        k = mt.searchsorted(r.t); b = mt.searchsorted(r.out) + 1; x = int(r.d)
        seg = (h[k:b] >= r.e + 1) if x == 1 else (l[k:b] + sp[k:b] <= r.e - 1); w = np.nonzero(seg)[0]
        if len(w): S.append((k + w[0], x, r.e + x, abs(r.tgt - r.e) if r.tgt == r.tgt else 40.0, r.risk if r.risk == r.risk and r.risk > 0 else 20.0))
    S.sort(); return m, mt, o, h, l, c, sp, np.array([s[0] for s in S]), np.array([s[1] for s in S]), np.array([s[2] for s in S]), np.array([s[3] for s in S]), np.array([s[4] for s in S])
def run(D, TF=5, R=1, TP1=10, TP2=20, SL=20):
    m, mt, o, h, l, c, sp, sb, sd, se = D[:10]; n = len(mt)
    g = m[['o', 'h', 'l', 'c']].resample(f'{TF}min').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    col = np.sign(g.c - g.o).to_numpy(); gend = mt.searchsorted(g.index + pd.Timedelta(minutes=TF)) - 1   # last M1 bar of each candle
    up3 = (col == 1) & (np.roll(col, 1) == 1) & (np.roll(col, 2) == 1); dn3 = (col == -1) & (np.roll(col, 1) == -1) & (np.roll(col, 2) == -1)
    trades = []; j = 0
    def nxt_sig(after):                                          # index of first signal with bar > after
        return int(np.searchsorted(sb, after, 'right'))
    def trade(k, x, e, tp, kind):
        """open at bar k price e; returns (exit bar, pnl, why, opposite signal index or None)."""
        jo = nxt_sig(k)
        while jo < len(sb) and sd[jo] == x: jo += 1             # first opposite signal
        lim = sb[jo] if jo < len(sb) else n
        a = k + 1; tg, st = e + x * tp, e - x * SL
        bid_h, bid_l, ask_h, ask_l = h[a:lim], l[a:lim], h[a:lim] + sp[a:lim], l[a:lim] + sp[a:lim]
        hs = np.nonzero(bid_l <= st)[0] if x == 1 else np.nonzero(ask_h >= st)[0]
        ht = np.nonzero(bid_h >= tg)[0] if x == 1 else np.nonzero(ask_l <= tg)[0]
        si = hs[0] if len(hs) else 10**12; ti = ht[0] if len(ht) else 10**12
        if si <= ti and si < 10**12: return a + si, -SL - 0.1, 'sl', None
        if ti < 10**12: return a + ti, tp - 0.1, 'tp', None
        if jo >= len(sb): return n - 1, (c[n - 1] - e) * x - (sp[n - 1] if x == 1 else 0), 'end', None
        px = c[lim] - (sp[lim] if x == 1 else 0); return lim, (px - e) * x - 0.1, 'opp', jo
    pend = None                                                  # signal index to start from
    while True:
        if pend is None:
            if j >= len(sb): break
            pend = j
        k, x, e = sb[pend], sd[pend], se[pend]; ex, p, why, jo = trade(k, x, e, TP1, 'first'); trades.append((mt[ex], p)); reent = 0
        while True:
            if why == 'opp': pend = jo; break
            if why in ('tp', 'end') or reent >= R: j = nxt_sig(ex); pend = None; break
            # stopped: wait for 3 candles of our colour or the next signal
            gi = np.searchsorted(gend, ex, 'right'); ok = np.nonzero((up3 if x == 1 else dn3)[gi:])[0]
            kk = None
            while len(ok):
                cand = gi + ok[0]
                if cand - 2 >= gi: kk = gend[cand]; break     # all 3 candles start after the stop
                ok = ok[1:]
            js = nxt_sig(ex)
            if kk is None or (js < len(sb) and sb[js] <= kk):
                j = js; pend = None
                if js < len(sb) and sd[js] != x: pend = js
                break
            e2 = c[kk] + (sp[kk] if x == 1 else 0); reent += 1
            ex, p, why, jo = trade(kk, x, e2, TP2, 're'); trades.append((mt[ex], p))
        if pend is None and j >= len(sb): break
    s = pd.Series([t[1] for t in trades], index=[t[0] for t in trades]).sort_index(); eq = s.cumsum().to_numpy()
    dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max(); mo = s.groupby(s.index.to_period('M')).sum(); D_ = s.groupby(s.index.normalize()).sum()
    best = cur = 0
    for v in s.to_numpy() < 0: cur = cur + 1 if v else 0; best = max(best, cur)
    return dict(year=round(s.sum()), trades=len(s), win=round(100 * (s > 0).mean()), PF=round(s[s > 0].sum() / -s[s < 0].sum(), 2), drop=round(dd), safe=round(1.5 * dd),
                worst_day=round(D_.min()), red_months=int((mo < 0).sum()), losses_row=best), mo
if __name__ == '__main__':
    for YR in ('2026', '2025'):
        D = prep(YR); print('=====', YR, '(plan: 2026 +11,993 drop 389 / 2025 +1,950 drop 292)', flush=True)
        for TF in (5, 1, 15):
            for R in (1, 2):
                r, mo = run(D, TF=TF, R=R); print(f'3 candles M{TF}, {R} re-entr{"y" if R == 1 else "ies"}:', r, flush=True)
                if TF == 5 and R == 1: print('   months:', ' '.join(f'{k.strftime("%b")} {v:+.0f}' for k, v in mo.items()))
# RESULTS 26 Dec (0.01): 2026 best M15 +971..978 (win 61%, PF 1.11, drop 292-332, 4 red months); M5 +777, M1 +812. 2025 M15 +558 drop 161. Plan: +11,993 / +1,950. REJECTED: TP $10 vs SL $20 needs 67% win; got ~60%.
# TP20/SL20 first trade (26 Dec): 2026 M15 +1,118 win 49% drop 410, 5 red months; M5 +808; M1 +1,058. 2025 M15 +261. REJECTED.
