"""Owner (1 Dec 2026): if the pullback after E falls into the A-C zone, the up-move has FAILED -> SELL instead (BUY for
the mirror shape). Entries: at A (sell stop when price reaches A), or on the break of C. Stop: $3 above the B line, or
fixed $30. Exit: trail $10 after +$20. Window 24 h from E, skip 12-15."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_af_more as M, research.owner_af_run as R, research.owner_af_ideas as I, research.owner_levels as O

def entries(m1, S, E, at='A', stop='B', ac_min=3.0, buf=3.0, lo=35, hi=65):
    b = O.bars(m1, 1); sw, r = M.swings(b, lo, hi); o, h, l = b.o.to_numpy(), b.h.to_numpy(), b.l.to_numpy()
    sp = m1.sp.reindex(b.index).fillna(0).to_numpy(); t = b.index; out = []; S, E = pd.Timestamp(S), pd.Timestamp(E)
    for k in range(3, len(sw)):
        A_, B_, C_, E_ = sw[k - 3], sw[k - 2], sw[k - 1], sw[k]; d0 = 1 if E_[0] == 'high' else -1
        ok = (A_[0] == 'low' and C_[1] < A_[1] - ac_min and E_[1] > B_[1]) if d0 == 1 else (A_[0] == 'high' and C_[1] > A_[1] + ac_min and E_[1] < B_[1])
        if not ok or not (S <= E_[2] < E): continue
        d = -d0; lvl = A_[1] if at == 'A' else C_[1]                     # trade AGAINST the failed shape
        j = t.searchsorted(E_[2]) + 1; jend = t.searchsorted(E_[2] + pd.Timedelta(hours=24)); got = None
        while j < min(jend, len(t)):
            if (d == -1 and l[j] <= lvl) or (d == 1 and h[j] + sp[j] >= lvl):
                px = min(lvl, o[j]) if d == -1 else max(lvl, o[j] + sp[j]); got = j; break
            j += 1
        if got is None or 12 <= t[got].hour <= 15: continue
        stp = (B_[1] - d * buf) if stop == 'B' else px - d * 30
        if (px - stp) * d <= 0: continue                     # stop must be on the losing side
        out.append(dict(t=t[got], d=d, line=lvl, how='fail ' + at, e=px, stop=stp, A=A_, B=B_, C=C_, E=E_))
    return pd.DataFrame(out)

if __name__ == '__main__':
    for f, S, E in (('data/XAUUSDb_M1_2025-12_2026-11.csv', '2026-01-05', '2026-11-26'), ('data/XAUUSDb_M1_2025-01_2025-08.csv', '2025-01-07', '2025-08-01')):
        m = I.load(f)
        for at in ('A', 'C'):
            for stp in ('B', '30'):
                st = entries(m, S, E, at=at, stop=stp)
                for ex in (dict(sl=30, trail=10, arm=20), dict(sl=30, tp=20)):
                    t = R.sim(m, st, **ex); may = t[(t.t >= '2026-05-01') & (t.t < '2026-06-01')]
                    print(S[:4], f'SELL at {at} stop {stp:2s} {list(ex)[1]}', R.stats(t), 'risk', round((st.e - st.stop).abs().median(), 1), 'May', round(may.pnl.sum()) if len(may) else '')
