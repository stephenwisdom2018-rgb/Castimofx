"""Owner (2 Dec 2026): Fibonacci on the A-B-C-E shape: after E, limit BUY at the `fib` retracement of the C->E leg
(golden zone 0.5 / 0.618 / 0.705), stop $3 under C (max $30), trail $15 after +$15. One entry per shape, 24 h, C holds."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_af_more as M, research.owner_levels as O

def entries(m1, S, E, fib=0.618, lo=35, hi=65, ac_min=3.0, cap=30.0, skip=((12, 15),)):
    b = O.bars(m1, 1); sw, r = M.swings(b, lo, hi); o, h, l = b.o.to_numpy(), b.h.to_numpy(), b.l.to_numpy(); t = b.index
    sp = m1.sp.reindex(t).fillna(0).to_numpy(); out = []; S, E = pd.Timestamp(S), pd.Timestamp(E)
    for k in range(3, len(sw)):
        A_, B_, C_, E_ = sw[k - 3], sw[k - 2], sw[k - 1], sw[k]; d = 1 if E_[0] == 'high' else -1
        ok = (A_[0] == 'low' and C_[1] < A_[1] - ac_min and E_[1] > B_[1]) if d == 1 else (A_[0] == 'high' and C_[1] > A_[1] + ac_min and E_[1] < B_[1])
        if not ok or not (S <= E_[2] < E): continue
        lvl = E_[1] - d * fib * abs(E_[1] - C_[1]); j = t.searchsorted(E_[2]) + 1; jend = t.searchsorted(E_[2] + pd.Timedelta(hours=24))
        while j < min(jend, len(t)):
            if (d == 1 and l[j] + sp[j] <= lvl) or (d == -1 and h[j] >= lvl):
                px = min(lvl, o[j] + sp[j]) if d == 1 else max(lvl, o[j]); stp = C_[1] - d * 3.0
                if 0 < (px - stp) * d <= cap and not any(a <= t[j].hour <= z for a, z in skip):
                    out.append(dict(t=t[j], d=d, line=lvl, how='fib', e=px, stop=stp, A=A_, B=B_, C=C_, E=E_))
                break
            if (d == 1 and l[j] < C_[1]) or (d == -1 and h[j] > C_[1]): break
            j += 1
    return pd.DataFrame(out)
