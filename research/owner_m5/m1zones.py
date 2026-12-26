"""Owner 26 Dec: the 5-minute zone plan, but the ZONES come from the 1-minute RSI: a finished RSI>=70 run makes a line at
its highest price, a finished RSI<=30 run a line at its lowest price (known when RSI leaves 70/30; the newest line rules).
At the line: green engulfing (covers the previous candle's high and low) touching/above the line, then 3 green candles
(engulfing counts as the 1st when it touches the line), 3rd close ABOVE the line -> BUY. Mirror below the line -> SELL.
One trade at a time; an opposite confirm closes it and takes the new side. Candles: M5 (CAND=5) or M1 (CAND=1).
TP / SL in $ (SL=line: stop $1 beyond the line, cap $20). Usage: python m1zones.py 2026-11 [2026-12 ...]"""
import os, sys
os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
argv = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.owner_af_ideas as I
TP = float(os.environ.get('TP', 10)); SLs = os.environ.get('SL', '10'); CAND = int(os.environ.get('CAND', 5))
m = I.load(os.environ.get('M1_FILE', 'data/XAUUSDb_M1_2025-12_2026-12.csv'))
d_ = m.c.diff(); up = d_.clip(lower=0).ewm(alpha=1 / 14).mean(); dn = (-d_.clip(upper=0)).ewm(alpha=1 / 14).mean()
R = (100 - 100 / (1 + up / dn)).to_numpy(); mh, ml = m.h.to_numpy(), m.l.to_numpy()
# zone line known at the M1 bar where the RSI run ends
lines = []; k = None
for i in range(len(R)):
    s = 'H' if R[i] >= 70 else ('L' if R[i] <= 30 else None)
    if k and s != k[0]: lines.append((m.index[i], k[1])); k = None
    if s == 'H': k = ['H', max(k[1], mh[i]) if k else mh[i]]
    elif s == 'L': k = ['L', min(k[1], ml[i]) if k else ml[i]]
LT = pd.DatetimeIndex([a for a, b in lines]); LV = np.array([b for a, b in lines])
b = m.resample(f'{CAND}min', label='left', closed='left').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last', 'sp': 'last'}).dropna()
o, h, l, c, sp, ix = b.o.to_numpy(), b.h.to_numpy(), b.l.to_numpy(), b.c.to_numpy(), b.sp.to_numpy(), b.index
close_t = ix + pd.Timedelta(minutes=CAND)
def line_at(k):                       # newest line finished before this candle closed... use lines known by candle open
    j = LT.searchsorted(ix[k], 'right') - 1
    return (LV[j], j) if j >= 0 else (None, None)
def eng(k, x): return (c[k] > o[k] if x == 1 else c[k] < o[k]) and h[k] >= h[k - 1] and l[k] <= l[k - 1]
def col(k, x): return c[k] > o[k] if x == 1 else c[k] < o[k]
def run(M0, M1):
    k0, k1 = ix.searchsorted(M0), ix.searchsorted(M1) - 1
    pos = None; eb = {1: None, -1: None}; cur = None; res = []; worst = 0.0
    def close(k, px, why):
        nonlocal pos
        e, x, t0, tp, st = pos; pl = (px - e) * x - (sp[k] if x == -1 else 0) * 0 - 0.1
        res.append(dict(t=t0, out=ix[k], d=x, e=round(e, 2), pnl=round(pl, 2), why=why)); pos = None
    for k in range(max(k0, 2), len(c)):
        if pos:
            e, x, t0, tp, st = pos
            adv = l[k] if x == 1 else h[k] + sp[k]; fav = h[k] if x == 1 else l[k] + sp[k]
            worst = min(worst, (adv - e) * x)
            if (adv <= st) if x == 1 else (adv >= st): close(k, st, 'SL')
            elif (fav >= tp) if x == 1 else (fav <= tp): close(k, tp, 'TP')
        if k > k1:
            if not pos: break
            continue
        L, zid = line_at(k)
        if L is None: continue
        if zid != cur: cur = zid; eb = {1: None, -1: None}
        for x in (1, -1):
            if eng(k, x) and ((h[k] >= L) if x == 1 else (l[k] <= L)): eb[x] = (k, h[k] >= L >= l[k])
            elif eb[x] and k >= eb[x][0] + (2 if eb[x][1] else 3) and col(k, x) and col(k - 1, x) and col(k - 2, x) and (c[k] - L) * x > 0:
                eb[x] = None
                if pos and pos[1] == x: continue
                if pos: close(k, c[k] + (sp[k] if pos[1] == -1 else 0), 'switch')
                e = c[k] + (sp[k] if x == 1 else 0)
                st = (L - x * 1.0) if SLs == 'line' else e - x * float(SLs)
                if SLs == 'line' and abs(e - st) > 20: st = e - x * 20
                if SLs == 'line' and (e - st) * x < 3: st = e - x * 3
                pos = (e, x, close_t[k], e + x * TP, st)
    return pd.DataFrame(res), worst
if __name__ == '__main__':
    for a in argv:
        M0 = pd.Timestamp(a); r, w = run(M0, M0 + pd.offsets.MonthBegin(1))
        if not len(r): print(a, 'no trades'); continue
        print(f"{a} candles M{CAND} TP{TP:g} SL{SLs}: net {r.pnl.sum():+.0f} | trades {len(r)} | win {100*(r.pnl>0).mean():.0f}% | TP {(r.why=='TP').sum()} SL {(r.why=='SL').sum()} switch {(r.why=='switch').sum()} | worst floating {w:.0f}")
# RESULTS 26 Dec (Nov | Dec 2026, 0.01): ALL ON 1 MINUTE (owner's ask): TP10/SL10 -206 | -156, TP10/SL20 -323 | -247,
#   TP20/SL20 -420 | -238, SL at line -233 | -118 (300-485 trades a month, many switches) -> loses.
#   1-min ZONES + 5-min candles: TP20/SL20 +333 | +214 (best), TP10/SL20 +46 | +266, TP10/SL10 -35 | +148.
# FULL 2026 (1-min zones, 5-min candles): TP20/SL20 +1,144, 1,155 trades, drop $401, 7/12 green (May -363); TP10/SL20 +417.
