"""Owner (20 Dec 2026): the FULL MIX that is running (EA v1.32/1.34 engines) with NO STOP LOSS.
Every first entry of every engine is held until its own target (no stop). Re-entries / 3-micro trades that only
exist after a stop disappear. Engines (as research/all_engines.py + M5 structure, research/mix_2025_build.py):
  Robust+ base (main, E-A zone, zone micro, double bottom; day rule +$20/BE) -> hold to its target price
  legs (p3, steps 1, TP $10, one at a time)                                   -> hold to +$10
  M5 3-green v2 (5R)                                                          -> hold to 5R
  M5 chain first trades (3R)                                                  -> hold to 3R
  M5 structure (entries_piv, trail $40 armed at +$40, one at a time)          -> no stop until +$40, then trail
Also prints the SAME build WITH the normal stops (check vs MIX 2026 $13,520).
Run (as the EA, corrected 7 Dec):
CASTIMO_FILES=data/XAUUSDb_M1_2025-12_2026-11.csv CASTIMO_FILL=market CASTIMO_SKIP_HOURS=8-13 python research/mix_no_stop.py 2026"""
import sys, os
os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
Y = sys.argv[1] if len(sys.argv) > 1 else '2026'
sys.argv = ['x', Y]
import numpy as np, pandas as pd
import research.all_engines as A, research.day_stop as DS, research.day_stop_report as R
import research.micro3_reentry as MR, research.more_opps as O, research.reentry_v2 as RV, research.leg_trades as LT
import research.m5_three as T, research.m5_chain as C, research.basket_hedge as BH
import research.owner_af_buyE as B, research.owner_af_run as OR, research.owner_af_ideas as I

FILE = os.environ['CASTIMO_FILES']
MID = os.environ.get('MID') == '1'
BIG = float(os.environ['STOP']) if os.environ.get('STOP') else None   # owner: very big stop $ on every first entry   # owner idea: no stop, but CLOSE EVERY OPEN TRADE AT MIDNIGHT (last bar of the server day)

def day_end(ix):
    d = ix.normalize().to_numpy(); last = np.empty(len(d), int); j = len(d) - 1
    for i in range(len(d) - 1, -1, -1):
        if i < len(d) - 1 and d[i] != d[i + 1]: j = i
        last[i] = j
    return last
S, E = DS.S, DS.E

# ---------- normal build (reference) ----------
base0, L0, G30, CH0 = A.engines()
m = I.load(FILE)
st = B.entries_piv(m, S, E, tf=5, piv=3)
r5 = OR.sim(m, st, sl=30, tp=999, trail=40, arm=40)
ref = {'main engines': sum(q[2] for q in base0 + L0 + G30 + CH0), 'M5 structure': r5.pnl.sum()}

# ---------- no-stop build: every trade as (engine, entry time, d, entry, target price or None, exit time, pnl, done) ----
TR = []
o, h, l, c, sp, idx, *_ = MR.ARR[0]
n = len(h); DE = day_end(idx)

def hold(i0, d, e, T_):
    """from bar after i0 until price reaches target T_ (sell side pays spread). -> (exit bar, done)"""
    z = DE[i0] + 1 if MID else n
    if d == 1: hit = np.nonzero(h[i0 + 1:z] >= T_)[0]
    else: hit = np.nonzero(l[i0 + 1:z] + sp[i0 + 1:z] <= T_)[0]
    if BIG:
        if d == 1: sh = np.nonzero(l[i0 + 1:z] <= e - BIG)[0]
        else: sh = np.nonzero(h[i0 + 1:z] + sp[i0 + 1:z] >= e + BIG)[0]
        if len(sh) and (not len(hit) or sh[0] <= hit[0]): return i0 + 1 + sh[0], 'sl'
    if len(hit): return i0 + 1 + hit[0], True
    return (DE[i0], 'mid') if MID else (n - 1, False)

# Robust+ base: first entries only, day rule on the result
bl = []
for x in MR.MAIN + MR.EAZ + O.MZd + MR.DB:
    t, p, fi, d, e, T_, ex = x
    if not (S <= str(t) < E): continue
    i0 = idx.get_loc(pd.Timestamp(t)); j, done = hold(i0, d, e, T_)
    pnl = (T_ - e) * d if done is True else (-BIG if done == 'sl' else (c[j] - e) * d)
    bl.append((pd.Timestamp(t), idx[j], pnl, d, e, done))
bl.sort(key=lambda q: q[0])
keep = R.kept([(a, b, p) for a, b, p, *_ in bl])
ks = set((a, b, round(p, 6)) for a, b, p in keep)
for a, b, p, d, e, done in bl:
    if (a, b, round(p, 6)) in ks: TR.append(('base', a, d, e, b, p, done))

# legs: same rule, no stop, one at a time (copy of LT.legs without the stop)
def legs_ns(fi=0, steps=1, tp=10):
    from castimofx.sweep import Swing
    df, spp = RV.prep[fi][0], RV.prep[fi][1]; oo, hh, ll = df.open.to_numpy(), df.high.to_numpy(), df.low.to_numpy()
    ix = df.index; N = len(hh); out = []; busy = -1; ev = []; de = day_end(ix); cc = df.close.to_numpy()
    for i in range(3, N - 3):
        if hh[i] == hh[i-3:i+4].max(): ev.append(Swing('H', hh[i], i, i + 3))
        if ll[i] == ll[i-3:i+4].min(): ev.append(Swing('L', ll[i], i, i + 3))
    ev.sort(key=lambda s: (s.confirmed, 0 if s.kind == 'H' else 1)); sw = []
    for s in ev:
        if sw and sw[-1].kind == s.kind:
            if (s.kind == 'H' and s.price > sw[-1].price) or (s.kind == 'L' and s.price < sw[-1].price): sw[-1] = s
            else: continue
        else: sw.append(s)
        j = len(sw) - 1
        if j < 2 * steps: continue
        d = 1 if s.kind == 'L' else -1
        same = [sw[j - 2 * k] for k in range(steps + 1)]
        if not all((same[k].price - same[k + 1].price) * d > 0 for k in range(steps)): continue
        u = s.confirmed + 1
        if u >= N or u <= busy or not LT.keepf(fi, ix[u], d, 'all'): continue
        e = oo[u] + (spp[u] if d == 1 else 0); tgt = e + d * tp
        w = None; z = de[u] + 1 if MID else N
        slh = None
        for v in range(u + 1, z):
            if BIG and ((ll[v] <= e - BIG) if d == 1 else (hh[v] + spp[v] >= e + BIG)): slh = v; break
            if (hh[v] >= tgt) if d == 1 else (ll[v] + spp[v] <= tgt): w = v; break
        if slh is not None:
            out.append((ix[u], d, e, ix[slh], -BIG - 0.1, 'sl')); busy = slh; continue
        if w is None and MID:
            out.append((ix[u], d, e, ix[de[u]], (cc[de[u]] - e) * d - 0.1, 'mid')); busy = de[u]; continue
        if w is None:
            out.append((ix[u], d, e, ix[N - 1], (c[N - 1] - e) * d, False)); busy = N; continue
        out.append((ix[u], d, e, ix[w], tp - 0.1, True)); busy = w
    return out
for a, d, e, b, p, done in legs_ns():
    if S <= str(a) < E: TR.append(('legs', a, d, e, b, p, done))

# 3-green and chain: patch run_trade = no stop (re-entries never fire: they need a loss)
REC = []
def run_ns(fi, d, u, entry, risk, tgt):
    df, spp = RV.prep[fi][0], RV.prep[fi][1]; hh, ll = df.high.to_numpy(), df.low.to_numpy(); N = len(hh)
    if MID:
        z = DEP[fi][u]
        for w in range(u + 1, z + 1):
            if (hh[w] >= tgt) if d == 1 else (ll[w] + spp[w] <= tgt):
                REC.append((df.index[u], d, entry, df.index[w], abs(tgt - entry) - 0.1, True)); return w, abs(tgt - entry) - 0.1
        REC.append((df.index[u], d, entry, df.index[z], (df.close.iat[z] - entry) * d - 0.1, 'mid'))
        return z, 0.0          # a midnight close is not a stop: no stop re-entry
    for w in range(u + 1, N):
        if BIG and ((ll[w] <= entry - BIG) if d == 1 else (hh[w] + spp[w] >= entry + BIG)):
            REC.append((df.index[u], d, entry, df.index[w], -BIG - 0.1, 'sl')); return w, 0.0   # first entries only
        if (hh[w] >= tgt) if d == 1 else (ll[w] + spp[w] <= tgt):
            REC.append((df.index[u], d, entry, df.index[w], abs(tgt - entry) - 0.1, True)); return w, abs(tgt - entry) - 0.1
    REC.append((df.index[u], d, entry, df.index[N - 1], (df.close.iat[N - 1] - entry) * d, False))
    return N - 1, 0.0
DEP = [day_end(pp[0].index) for pp in RV.prep]
C.run_trade = run_ns
REC.clear(); g3 = T.trades(30, '3g', 'above', 68, 5, None, re=1, rr_re=5, overlap=True)
times = set(q[0] for q in g3)
for a, d, e, b, p, done in REC:
    if pd.Timestamp(a) in times: TR.append(('3green', pd.Timestamp(a), d, e, pd.Timestamp(b), p, done))
REC.clear(); ch = C.chains(3, 8, 15)
times = set(pd.Timestamp(q[0]) for q in ch)
for a, d, e, b, p, done in REC:
    if pd.Timestamp(a) in times: TR.append(('chain', pd.Timestamp(a), d, e, pd.Timestamp(b), p, done))

# M5 structure: no stop until +$40, then trail $40 (stop never below entry), one at a time
mh, ml, ms, mt, mc = m.h.to_numpy(), m.l.to_numpy(), m.sp.to_numpy(), m.index, m.c.to_numpy()
busy = pd.Timestamp(0); DEM = day_end(mt)
for r in st.sort_values('t', kind='stable').itertuples():
    if r.t <= busy: continue
    d, e = r.d, r.e; j = mt.searchsorted(r.t); stop = (e - d * BIG) if BIG else None; best = e; k = j + 1; px = None
    zz = DEM[j] + 1 if MID else len(mt)
    if MID and j == DEM[j]:
        TR.append(('M5', r.t, d, e, mt[j], (mc[j] - e) * d - 0.1, 'mid')); busy = mt[j]; continue
    while k < zz:
        hi, lo = (mh[k], ml[k]) if d == 1 else (ml[k] + ms[k], mh[k] + ms[k])
        if stop is not None and ((d == 1 and lo <= stop) or (d == -1 and lo >= stop)): px = stop; break
        best = max(best, hi) if d == 1 else min(best, hi)
        if (best - e) * d >= 40:
            s2 = max(e, best - 40) if d == 1 else min(e, best + 40)
            stop = s2 if stop is None else (max(stop, s2) if d == 1 else min(stop, s2))
        k += 1
    if px is None and MID:
        k = DEM[j]; TR.append(('M5', r.t, d, e, mt[k], (mc[k] - e) * d - 0.1, 'mid')); busy = mt[k]
    elif px is None:
        k = len(mt) - 1; TR.append(('M5', r.t, d, e, mt[k], (mc[k] - e) * d, False)); busy = mt[k]
    else:
        TR.append(('M5', r.t, d, e, mt[k], (px - e) * d - 0.1, 'sl' if (px - e) * d < 0 else True)); busy = mt[k]

# ---------- report ----------
df = pd.DataFrame(TR, columns=['eng', 't', 'd', 'e', 'x', 'pnl', 'done'])
df['t'] = pd.to_datetime(df.t); df['x'] = pd.to_datetime(df.x)
df['mid'] = df.done.astype(str) == 'mid'; df['tp'] = df.done.astype(str) == 'True'; df['sl'] = df.done.astype(str) == 'sl'
df['done'] = df.tp | df.mid | df.sl
if BIG:
    dser0 = df[df.done].groupby(df.x.dt.normalize()).pnl.sum()
    print('BIG STOP $%.0f: trades %d | hit target %d | stopped %d (sum $%.0f) | still open %d (sum $%.0f) | net $%.0f | worst day $%.0f' % (
        BIG, len(df), df.tp.sum(), df.sl.sum(), df[df.sl].pnl.sum(), (~df.done).sum(), df[~df.done].pnl.sum(), df.pnl.sum(), dser0.min()))
days = DS.DAYS
ends = [mt.searchsorted(dd + pd.Timedelta(hours=23, minutes=59)) - 1 for dd in days]
closed = np.zeros(len(days)); fl = np.zeros(len(days)); nopen = np.zeros(len(days), int)
dpos = {dd: i for i, dd in enumerate(days)}
for q in df.itertuples():
    if q.done:
        k = days.searchsorted(q.x.normalize())
        if k < len(days): closed[k] += q.pnl
    for k, b in enumerate(ends):
        if q.t <= mt[b] < q.x or (not q.done and q.t <= mt[b]):
            fl[k] += (mc[b] - q.e) * q.d; nopen[k] += 1
eq = np.cumsum(closed) + fl
dd_ = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
print(Y, 'WITH normal stops: main engines $%.0f + M5 $%.0f = $%.0f' % (ref['main engines'], ref['M5 structure'], sum(ref.values())))
g = df.groupby('eng').agg(trades=('pnl', 'size'), took_profit=('done', 'mean'), still_open=('done', lambda s: (~s).sum()),
                          closed=('pnl', lambda s: s[df.loc[s.index, 'done']].sum()), open_loss=('pnl', lambda s: s[~df.loc[s.index, 'done']].sum()))
g['took_profit'] = (100 * g.took_profit).round(0)
print(g.round(0).to_string())
tot_closed = df[df.done].pnl.sum(); tot_open = df[~df.done].pnl.sum()
if MID:
    dser = pd.Series(closed, index=days); w = dser.resample('W-FRI').sum()
    print('MIDNIGHT CLOSE: took profit %.0f%%, closed at midnight %d (profit %d, loss %d) sum $%.0f | TP sum $%.0f | worst day $%.0f | best day $%.0f | red days %d of %d | worst week $%.0f' % (
        100 * df.tp.mean(), df.mid.sum(), (df.mid & (df.pnl > 0)).sum(), (df.mid & (df.pnl <= 0)).sum(), df[df.mid].pnl.sum(), df[df.tp].pnl.sum(),
        dser.min(), dser.max(), (dser < 0).sum(), len(dser), w.min()))
    print('weeks', [(str(k.date()), round(v)) for k, v in w.items()])
    print(df.groupby('eng').pnl.agg(['count', 'sum']).round(0).to_string())
print(f'NO STOP total: trades {len(df)} | took profit {100*df.done.mean():.0f}% | still open {(~df.done).sum()} | '
      f'closed ${tot_closed:,.0f} | open loss at end ${tot_open:,.0f} | net ${tot_closed+tot_open:,.0f} | '
      f'worst open loss ${fl.min():,.0f} | most open trades {nopen.max()} | drawdown (min bal) ${dd_:,.0f} | safe ${1.5*dd_:,.0f}')
mo = pd.Series(closed + np.r_[fl[0], np.diff(fl)], index=days).resample('ME').sum()
print('months (closed + change in open loss):', [(str(k)[:7], round(v)) for k, v in mo.items()])
od = df[~df.done].sort_values('t')
print(od[['eng', 't', 'd', 'e', 'pnl']].round(1).to_string(index=False))
df.to_csv(f'research/mix_no_stop_{Y}{"_mid" if MID else ""}{"_sl%d" % BIG if BIG else ""}.csv', index=False)
