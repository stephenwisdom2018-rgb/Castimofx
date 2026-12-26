"""Owner 26 Dec: the structure plan, built ON the 1-minute chart with RSI swings (not M5 pivots):
RSI 14 >= 70 = a high H (highest price of that RSI>=70 run), then price falls until RSI <= 30 = a low L (lowest price of
that run), then up again: when price comes back up and SWEEPS H -> BUY (buy stop at H). Stop $1 under L (cap), trail.
Sell = mirror (RSI <= 30 low, then RSI >= 70 high, sell when price sweeps back down through the low).
hh=True also needs H above the previous RSI-70 high (as the M5 plan's 'higher high'). One trade at a time. 2026, 0.01."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.owner_af_run as OR, research.owner_af_ideas as I
m = I.load('data/XAUUSDb_M1_2025-12_2026-12.csv'); S, E = pd.Timestamp('2026-01-01'), pd.Timestamp('2026-12-24')
c = m.c; d_ = c.diff(); up = d_.clip(lower=0).ewm(alpha=1 / 14).mean(); dn = (-d_.clip(upper=0)).ewm(alpha=1 / 14).mean()
R = (100 - 100 / (1 + up / dn)).to_numpy(); t = m.index; o, h, l, sp = m.o.to_numpy(), m.h.to_numpy(), m.l.to_numpy(), m.sp.to_numpy()

def runs(hi=70, lo=30):
    """RSI runs: list of (kind 'H'/'L', price, end bar = bar where the run is known finished)."""
    out = []; k = None
    for i in range(len(R)):
        if R[i] >= hi:
            if k and k[0] == 'H': k[1] = max(k[1], h[i])
            else:
                if k: out.append((k[0], k[1], i))
                k = ['H', h[i]]
        elif R[i] <= lo:
            if k and k[0] == 'L': k[1] = min(k[1], l[i])
            else:
                if k: out.append((k[0], k[1], i))
                k = ['L', l[i]]
    return out

def setups(hi=70, lo=30, hh=True, cap=20.0, wait_h=8):
    rs = runs(hi, lo); res = []; lastH = lastL = None
    for a in range(1, len(rs)):
        k0, p0, i0 = rs[a - 1]; k1, p1, i1 = rs[a]          # previous run, this run
        if k1 == k0: continue
        # buy: H (run a-1) then L (run a) -> wait for price back at H, known from the bar where L's run ended
        d = 1 if k0 == 'H' else -1
        prevX = lastH if d == 1 else lastL
        if k0 == 'H': lastH_new = p0
        else: lastL_new = p0
        ok = (not hh) or (prevX is not None and d * (p0 - prevX) > 0)
        if k0 == 'H': lastH = p0
        else: lastL = p0
        if not ok: continue
        lvl, f = p0, p1; j = rs[a + 1][2] if a + 1 < len(rs) else len(t)   # L known when its run ends (next run starts)
        # we know L is final only when RSI leaves the zone; use the bar the L-run ended = start of next run
        end = t.searchsorted(t[min(j, len(t) - 1)] + pd.Timedelta(hours=wait_h))
        for q in range(j, min(end, len(t))):
            if (l[q] <= f) if d == 1 else (h[q] + sp[q] >= f): break        # broke the low first: setup over
            if (h[q] + sp[q] >= lvl) if d == 1 else (l[q] <= lvl):
                if not (S <= t[q] < E): break
                e = max(lvl, o[q] + sp[q]) if d == 1 else min(lvl, o[q])
                stp = f - 1.0 if d == 1 else f + 1.0
                if abs(e - stp) > cap: stp = e - d * cap
                res.append(dict(t=t[q], d=d, e=e, stop=stp)); break
    return pd.DataFrame(res)

def rep(r):
    if not len(r): return 'no trades'
    eq = r.pnl.cumsum().to_numpy(); dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()
    mo = r.groupby(r.out.dt.to_period('M')).pnl.sum(); gp, gl = r.pnl[r.pnl > 0].sum(), -r.pnl[r.pnl < 0].sum()
    return f"net {r.pnl.sum():+.0f} | trades {len(r)} ({len(r)/253:.1f}/day) | win {100*(r.pnl>0).mean():.0f}% | PF {gp/gl:.2f} | drop {dd:.0f} | green {(mo>0).sum()}/12 | months {[round(v) for v in mo]}"

if __name__ == '__main__':
    for hh, cap, trail in ((True, 20, 40), (False, 20, 40), (True, 10, 20), (False, 10, 20), (True, 20, 20), (False, 30, 40)):
        st = setups(hh=hh, cap=cap); r = OR.sim(m, st, sl=30, tp=999, trail=trail, arm=trail)
        print(f"higher-high {hh} cap {cap} trail {trail}: setups {len(st)} |", rep(r), flush=True)
        r.to_csv(f'research/m1_rsi_structure_hh{int(hh)}_cap{cap}_tr{trail}.csv', index=False)
