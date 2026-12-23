"""Owner 20 Dec 2026: $10K funded, FULL MIX at LOT (default 0.02). When the DAY's loss (equity now - equity at the
day start, open trades included) reaches -$PAUSE (default 300): CLOSE ALL open trades and no new trades until the
next day. Minute by minute (M1 close; sells valued at the ask = close + spread). One month.
Every trade of the normal MIX build is recorded with its direction and entry price (functions patched to record).
Run: CASTIMO_FILES=data/XAUUSDb_M1_2025-12_2026-11.csv CASTIMO_FILL=market CASTIMO_SKIP_HOURS=8-13 \
     python research/prop10k_closeall.py 2026-03"""
import sys, os
MON = sys.argv[1] if len(sys.argv) > 1 else '2026-03'
os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import numpy as np, pandas as pd
LOT = float(os.environ.get('LOT', '2')); PAUSE = float(os.environ.get('PAUSE', '300'))
FUNDED = os.environ.get('FUNDED', '1') == '1'

DET = {}   # (entry time, exit time, round(pnl,4)) -> (d, entry)
def key(t, ex, p): return (pd.Timestamp(t), pd.Timestamp(ex), round(float(p), 4))

import research.micro3_reentry as MR
import research.more_trades as MT
def reentries_rec(trades, max_n, tgt_mode, hours=24, with_exit=False):
    out = []
    for t, p, fi, d, e, T, ex in trades:
        if p >= 0: continue
        o, h, l, c, sp, idx, up, dn = MR.ARR[fi]; n = len(c)
        j = idx.get_loc(ex); k = 0
        while k < max_n:
            sig = up if d == 1 else dn
            u = next((v for v in range(j + 1, min(n, j + hours * 60)) if sig[v]), None)
            if u is None or not MT.keep(fi, idx[u], d): break
            ent = c[u] + (sp[u] if d == 1 else 0)
            ext = l[j:u + 1].min() if d == 1 else h[j:u + 1].max()
            risk = max(abs(ent - ext) + 1, 5); stop = ent - d * risk
            tgt = T if tgt_mode == 'orig' else ent + d * (2 if tgt_mode == '2R' else float(tgt_mode)) * risk
            if (tgt - ent) * d <= 0: break
            res = None
            for v in range(u + 1, n):
                if (l[v] <= stop) if d == 1 else (h[v] + sp[v] >= stop): res = -risk; break
                if (h[v] >= tgt) if d == 1 else (l[v] + sp[v] <= tgt): res = abs(tgt - ent); break
            if res is None: break
            DET[key(idx[u], idx[v], res)] = (d, ent)
            out.append((idx[u], res, idx[v]) if with_exit else (idx[u], res)); k += 1
            if res > 0: break
            j = v
    return out
MR.reentries = reentries_rec

import research.m5_chain as C
_run = C.run_trade
def run_rec(fi, d, u, entry, risk, tgt):
    w, p = _run(fi, d, u, entry, risk, tgt)
    idx = C.RV.prep[fi][0].index
    DET[key(idx[u], idx[w], p)] = (d, entry)
    return w, p
C.run_trade = run_rec

import research.leg_trades as LT
from castimofx.sweep import Swing
def legs_rec(fi, kind, steps, tp, cap, flt='all'):          # = LT.legs ('p3') + record
    df, sp = LT.RV.prep[fi][0], LT.RV.prep[fi][1]; o, h, l = df.open.to_numpy(), df.high.to_numpy(), df.low.to_numpy()
    idx = df.index; n = len(h); out = []; busy = -1; ev = []
    for i in range(3, n - 3):
        if h[i] == h[i-3:i+4].max(): ev.append(Swing('H', h[i], i, i + 3))
        if l[i] == l[i-3:i+4].min(): ev.append(Swing('L', l[i], i, i + 3))
    ev.sort(key=lambda s: (s.confirmed, 0 if s.kind == 'H' else 1)); sw = []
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
        if u >= n or u <= busy or not LT.keepf(fi, idx[u], d, flt): continue
        e = o[u] + (sp[u] if d == 1 else 0)
        risk = max(abs(e - s.price) + 1, 5)
        if cap and risk > cap: risk = cap
        tdist = (opp[0].price - e) * d if tp == 'high' else tp
        if tdist < 2: continue
        stop, tgt = e - d * risk, e + d * tdist
        for v in range(u, n):
            if (l[v] <= stop) if d == 1 else (h[v] + sp[v] >= stop):
                out.append((idx[u], idx[v], -risk - 0.1)); DET[key(idx[u], idx[v], -risk - 0.1)] = (d, e); busy = v; break
            if v > u and ((h[v] >= tgt) if d == 1 else (l[v] + sp[v] <= tgt)):
                out.append((idx[u], idx[v], tdist - 0.1)); DET[key(idx[u], idx[v], tdist - 0.1)] = (d, e); busy = v; break
    return out
LT.legs = legs_rec

import research.all_engines as A, research.day_stop as DS
import research.owner_af_buyE as B, research.owner_af_run as OR, research.owner_af_ideas as I
for x in MR.MAIN + MR.EAZ + MR.DB:
    DET[key(x[0], x[6], x[1])] = (x[3], x[4])
import research.more_opps as O
for x in O.MZd:
    DET[key(x[0], x[6], x[1])] = (x[3], x[4])
base, L, G3, CH = A.engines()
m = I.load(os.environ['CASTIMO_FILES']); st = B.entries_piv(m, DS.S, DS.E, tf=5, piv=3)
r = OR.sim(m, st, sl=30, tp=999, trail=40, arm=40)
s5 = st.sort_values('t', kind='stable').set_index('t')
KEEP = os.environ.get('KEEP')   # e.g. 'main,E-A zone' -> only these engines
src = {}
for nm, lst in (('main', MR.MAIN), ('E-A zone', MR.EAZ), ('zone micro', O.MZd), ('double bottom', MR.DB)):
    for x in lst: src[(pd.Timestamp(x[0]), pd.Timestamp(x[6]))] = nm
lab = [src.get((pd.Timestamp(q[0]), pd.Timestamp(q[1])), '3-micro re-entry') for q in base] + ['legs'] * len(L) + \
      ['M5 3-green'] * len(G3) + ['M5 chain'] * len(CH)
X = []; labs = []
for q, lb in zip(base + L + G3 + CH, lab):
    if KEEP and lb not in KEEP.split(','): continue
    k = key(q[0], q[1], q[2])
    if k not in DET:   # base tuples keep pnl as in the source list; try a looser match
        cand = [v for kk, v in DET.items() if kk[0] == k[0] and kk[1] == k[1]]
        if not cand: raise SystemExit(f'no detail for {k}')
        DET[k] = cand[0]
    X.append((pd.Timestamp(q[0]), pd.Timestamp(q[1]), float(q[2])) + DET[k])
for a, b, p in zip(r.t, r.out, r.pnl) if not KEEP or 'M5 structure' in KEEP.split(',') else []:
    row = s5.loc[a]; row = row.iloc[0] if isinstance(row, pd.DataFrame) else row
    X.append((pd.Timestamp(a), pd.Timestamp(b), float(p), int(row.d), float(row.e)))
print('engines', KEEP or 'FULL MIX', '| trades in the year', len(X), 'sum $%.0f at 0.01 (full MIX check $13,520)' % sum(q[2] for q in X))

# ---------- one month, minute by minute ----------
mt = m.index; mc = m.c.to_numpy(); ms = m.sp.to_numpy()
YEAR = MON == 'year'   # whole 2026 + a $10K challenge started every Monday (pass +$800, fail day -$400 / -$1,000)
if YEAR:
    sel = (mt >= pd.Timestamp(DS.S)) & (mt < pd.Timestamp(DS.E))
    X = sorted([q for q in X if DS.S <= str(q[0]) < DS.E], key=lambda q: q[0])
else:
    sel = (mt.strftime('%Y-%m') == MON)
    X = sorted([q for q in X if q[0].strftime('%Y-%m') == MON], key=lambda q: q[0])
k0, k1 = np.nonzero(sel)[0][[0, -1]]
EQ = []   # per day: (day, equity at day start, lowest equity in day, equity at day end)
ent = {}
for q in X: ent.setdefault(mt.searchsorted(q[0]), []).append(q)
openq = []; closed = 0.0; bal0 = 10000.0
day = None; day_start_eq = 0.0; paused = False; rows = []; status = 'running'; cut = []
def fl(q, k): return LOT * ((mc[k] - q[4]) if q[3] == 1 else (q[4] - mc[k] - ms[k]))
for k in range(k0, k1 + 1):
    dd = mt[k].normalize()
    if dd != day:
        if day is not None:
            rows.append((day, day_closed, day_low, bal0 + closed, ncut)); EQ.append((day, day_start_eq, day_start_eq + day_low, eq))
        day = dd; paused = False; day_start_eq = closed + sum(fl(q, k - 1) for q in openq); day_closed = 0.0; day_low = 0.0; ncut = 0
    for q in ent.get(k, []):
        if not paused: openq.append(q)
    still = []
    for q in openq:                       # normal exits
        if mt[k] >= q[1]: closed += LOT * q[2]; day_closed += LOT * q[2]
        else: still.append(q)
    openq = still
    eq = closed + sum(fl(q, k) for q in openq); chg = eq - day_start_eq; day_low = min(day_low, chg)
    if not paused and chg <= -PAUSE:      # owner: close everything, pause until tomorrow
        for q in openq:
            v = fl(q, k); closed += v; day_closed += v
        ncut = len(openq); cut.append((mt[k], len(openq), round(chg)))
        openq = []; paused = True
rows.append((day, day_closed, day_low, bal0 + closed, ncut)); EQ.append((day, day_start_eq, day_start_eq + day_low, eq))
if YEAR:
    out = []
    for i, (d0, s0, _, _) in enumerate(EQ):
        if d0.dayofweek != 0: continue
        res = 'open'; n = 0; low = 10000.0
        for d1, sd, lo, en in EQ[i:]:
            n += 1; low = min(low, 10000 + lo - s0)
            if lo - sd <= -400: res = 'FAIL day'; break
            if 10000 + lo - s0 <= 9000: res = 'FAIL max'; break
            if 10000 + en - s0 >= 10800: res = 'PASS'; break
        out.append(dict(start=d0.strftime('%d %b'), result=res, days=n, lowest=round(low)))
    t = pd.DataFrame(out); print(t.to_string(index=False))
    ps = t[t.result == 'PASS']
    print(f'starts {len(t)} | pass {len(ps)} | pass <= 10 days {(ps.days <= 10).sum()} | fail {t.result.str.startswith("FAIL").sum()} | '
          f'avg days {ps.days.mean():.1f} | lowest ${t.lowest.min()} (max drawdown ${10000 - t.lowest.min()}) | year ${closed:.0f} | close-all days {len(cut)}')
    raise SystemExit
lowest = bal0; out = []
for d0, pc, lowd, b, nc in rows:
    lowest = min(lowest, b)
    note = ''
    if status == 'running':
        if lowd <= -400: status = note = 'FAIL day -4%'
        elif b <= 9000: status = note = 'FAIL max -10%'
        elif not FUNDED and b >= 10800: status = note = 'PASS'
    print(f"{d0:%a %d %b}  day ${pc:7.0f}  lowest in day ${lowd:6.0f}  balance ${b:7.0f}  {'CLOSED ALL (%d trades)' % nc if nc else ''} {note}")
print(f'month ${closed:.0f} | lowest balance ${lowest:.0f} | close-all days {len(cut)} | result {status}')
