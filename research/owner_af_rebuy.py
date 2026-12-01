"""Owner (1 Dec 2026): stop loss under F; if the stop is hit, wait for price to come back to the B line, buy it again
(buy stop at the line, gaps fill at the open) with the stop again under F (the lowest low since E, minus $buf).
Up to `tries` re-buys, only inside the 24 h window from E; optional cancel when price breaks C.
At-line entries before any F keep the fixed $30 stop. Exit: trail $10 after +$20. One trade at a time, 0.01, $0.10."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.apostle as A, research.owner_af_more as M, research.owner_af_run as R
K = dict(lo=35, hi=65, skip=((12, 15),), ac_min=3, reentry=2, away=10)

def run(m1, st, tries=2, buf=3.0, cancel_c=True, sl=30.0, trail=10.0, arm=20.0, comm=0.10, fmin=0.0, fmax=1e9):
    """fmin/fmax: use the F stop only when its distance is between fmin and fmax $; otherwise the fixed $sl stop."""
    mh, ml, mo, ms, mt = m1.h.to_numpy(), m1.l.to_numpy(), m1.o.to_numpy(), m1.sp.to_numpy(), m1.index
    busy = -1; rows = []; st = st.sort_values('t', kind='stable')   # earliest entry first
    for r in st.itertuples():
        j = mt.searchsorted(r.t)
        if j <= busy: continue
        d, e, line = r.d, r.e, r.line; jE = mt.searchsorted(r.E[2]); jend = mt.searchsorted(r.E[2] + pd.Timedelta(hours=24))
        ext = lambda a, b: (ml[a:b].min() if d == 1 else (mh[a:b] + ms[a:b]).max())
        pick = lambda st_, e_: st_ if fmin <= abs(e_ - st_) <= fmax else e_ - d * sl
        stop = pick(ext(jE, j) - d * buf, e) if (r.how == 'after F' and j > jE) else e - d * sl
        left = tries
        while True:
            best = e; worst = 0.0; k = j; px = None
            while k < len(mt):
                lo = ml[k] if d == 1 else mh[k] + ms[k]; hi = mh[k] if d == 1 else ml[k] + ms[k]
                if (d == 1 and lo <= stop) or (d == -1 and lo >= stop): px = stop; break
                worst = min(worst, (lo - e) * d)
                if k > j:
                    best = max(best, hi) if d == 1 else min(best, hi)
                    if (best - e) * d >= arm: stop = max(stop, e, best - trail) if d == 1 else min(stop, e, best + trail)
                k += 1
            if px is None: break
            pnl = (px - e) * d - comm; rows.append(dict(t=mt[j], out=mt[k], pnl=pnl, worst=worst, kind='first' if left == tries else 're-buy'))
            busy = k
            if pnl > 0 or left <= 0: break
            # stopped: wait for the return to the line (buy stop), inside the window
            q = k + 1; ok = False
            while q < min(jend, len(mt)):
                if cancel_c and ((d == 1 and ml[q] < r.C[1]) or (d == -1 and mh[q] > r.C[1])): break
                if (d == 1 and mh[q] + ms[q] >= line) or (d == -1 and ml[q] <= line):
                    ok = not (12 <= mt[q].hour <= 15); break
                q += 1
            if not ok: break
            j = q; e = max(line, mo[q] + ms[q]) if d == 1 else min(line, mo[q]); stop = pick(ext(jE, q) - d * buf, e); left -= 1
    return pd.DataFrame(rows)

if __name__ == '__main__':
    A.FILE = 'data/XAUUSDb_M1_2025-12_2026-11.csv'; m26 = A.load(); A.FILE = 'data/XAUUSDb_M1_2025-01_2025-08.csv'; m25 = A.load()
    s26 = M.setups(m26, '2026-01-05', '2026-11-26', **K); s25 = M.setups(m25, '2025-01-07', '2025-08-01', **K)
    for tries in (0, 1, 2, 3):
        for cc in (True, False):
            a = run(m26, s26, tries=tries, cancel_c=cc); b = run(m25, s25, tries=tries, cancel_c=cc)
            rb = a[a.kind == 're-buy']
            print(f're-buys {tries} cancel at C {cc}: 2026', R.stats(a), f're-buys {len(rb)} net {round(rb.pnl.sum())}', '| 2025', R.stats(b))
