"""Owner (3 Dec 2026): A-B-C then buy at D, WITHOUT waiting for E.
BUY: A = swing low (RSI14 <= lo), B = swing high (RSI >= hi) -> line B, C = new low at least `ac_min` $ below A,
then BUY when price breaks back above line B (= D). Fill: buy stop at line B (open price if it gaps over).
Stop: $1 under C, capped at `cap` $ (or a fixed `sl`). SELL = mirror. Swings are used only after they are confirmed
(RSI crossed the other level), C is the lowest low since B up to the break (known at that time), no look-ahead.
One entry per shape, break must come within `max_h` hours of B's confirmation."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_levels as O, research.owner_af_ideas as I, research.owner_af_run as R
import research.owner_af_more as M

def swings_conf(b, lo, hi):
    """like owner_af_more.swings but also the bar index where each swing became known."""
    r = M.W.rsi(b.c.to_numpy()); H, L = b.h.to_numpy(), b.l.to_numpy(); out = []; st = 0; ext = ei = None
    for i in range(20, len(r)):
        if st == 0:
            if r[i] <= lo: st, ext, ei = -1, L[i], i
            elif r[i] >= hi: st, ext, ei = 1, H[i], i
            continue
        if st == -1:
            if L[i] < ext: ext, ei = L[i], i
            if r[i] >= hi: out.append(('low', ext, ei, i)); st, ext, ei = 1, H[i], i
        else:
            if H[i] > ext: ext, ei = H[i], i
            if r[i] <= lo: out.append(('high', ext, ei, i)); st, ext, ei = -1, L[i], i
    return out

def entries(m1, S, E, lo=35, hi=65, ac_min=3.0, cap=20.0, max_h=24, skip=((12, 15),)):
    b = O.bars(m1, 1); sw = swings_conf(b, lo, hi); t = b.index
    o, h, l = b.o.to_numpy(), b.h.to_numpy(), b.l.to_numpy(); sp = m1.sp.reindex(t).fillna(0).to_numpy()
    S, E = pd.Timestamp(S), pd.Timestamp(E); out = []
    for k in range(1, len(sw)):
        A_, B_ = sw[k - 1], sw[k]
        d = 1 if A_[0] == 'low' else -1                   # A low + B high -> buy; A high + B low -> sell
        line, j = B_[1], B_[3] + 1                         # watch from the bar after B is confirmed
        end = t.searchsorted(t[B_[3]] + pd.Timedelta(hours=max_h)); ext = None
        for i in range(j, min(end, len(t))):
            ext = (l[i] if ext is None else min(ext, l[i])) if d == 1 else (h[i] if ext is None else max(ext, h[i]))
            far = (A_[1] - ext >= ac_min) if d == 1 else (ext - A_[1] >= ac_min)
            hit = (h[i] + sp[i] >= line) if d == 1 else (l[i] <= line)
            if hit and i > j:
                if not far: break                          # broke B before making C -> no shape
                if not (S <= t[i] < E) or any(a <= t[i].hour <= z for a, z in skip): break
                e = max(line, o[i] + sp[i]) if d == 1 else min(line, o[i])
                stp = ext - 1.0 if d == 1 else ext + 1.0
                if abs(e - stp) > cap: stp = e - d * cap
                out.append(dict(t=t[i], d=d, e=e, stop=stp, line=line, A=A_[1], B=line, C=ext)); break
    return pd.DataFrame(out)

if __name__ == '__main__':
    m = I.load('data/XAUUSDb_M1_2025-12_2026-11.csv')
    for mo, S, E in (('Nov', '2026-11-01', '2026-11-26'),):
        for cap in (20, 10):
            st = entries(m, S, E, cap=cap)
            for nm, kw in (('trail 15', dict(sl=30, trail=15, arm=15)), ('tp 15', dict(sl=30, tp=15)), ('tp 10', dict(sl=30, tp=10))):
                r = R.sim(m, st, **kw); print(mo, 'cap', cap, nm, R.stats(r), flush=True)
