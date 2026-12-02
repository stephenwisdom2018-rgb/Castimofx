"""Owner (2 Dec 2026, M1 chart): at line B, BUY when 3 GREEN candles close ABOVE the MA10 at the line; stop right under
those 3 candles (small stop). It may stop out several times with small losses before the real move; enter again on the
next 3 greens (inside 24 h from E, while C holds). SELL mirrors. Same A-B-C-E shapes as the main engine.
  tol      : the 3-candle group must reach the B line (its low <= B + tol) - "at B"
  need_rsi : also require RSI <= 30 in the pullback first (the old at-line condition)
  buf      : stop $buf under the lowest low of the 3 candles; risk capped at $cap (skipped if larger)"""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_af_more as M, research.owner_levels as O

def entries(m1, S, E, lo=35, hi=65, ac_min=3.0, tol=2.0, need_rsi=False, buf=0.5, cap=15.0, skip=((12, 15),), max_h=24):
    b = O.bars(m1, 1); sw, r = M.swings(b, lo, hi)
    o, h, l, c, ma = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c', 'ma')); t = b.index
    sp = m1.sp.reindex(t).fillna(0).to_numpy(); out = []; S, E = pd.Timestamp(S), pd.Timestamp(E)
    for k in range(3, len(sw)):
        A_, B_, C_, E_ = sw[k - 3], sw[k - 2], sw[k - 1], sw[k]; d = 1 if E_[0] == 'high' else -1
        ok = (A_[0] == 'low' and C_[1] < A_[1] - ac_min and E_[1] > B_[1]) if d == 1 else (A_[0] == 'high' and C_[1] > A_[1] + ac_min and E_[1] < B_[1])
        if not ok or not (S <= E_[2] < E): continue
        line = B_[1]; j = t.searchsorted(E_[2]) + 3; jend = t.searchsorted(E_[2] + pd.Timedelta(hours=max_h)); rs = False
        while j < min(jend, len(t) - 1):
            if (d == 1 and l[j] < C_[1]) or (d == -1 and h[j] > C_[1]): break
            if (d == 1 and r[j - 1] <= 30) or (d == -1 and r[j - 1] >= 70): rs = True
            g = range(j - 2, j + 1)
            if (not need_rsi or rs) and all((c[q] - o[q]) * d > 0 and (c[q] - ma[q]) * d > 0 for q in g):
                ext = min(l[q] for q in g) if d == 1 else max(h[q] for q in g)
                at = (ext <= line + tol) if d == 1 else (ext >= line - tol)
                near = (ext >= line - 10) if d == 1 else (ext <= line + 10)       # still around the line, not far under it
                if at and near:
                    e = c[j] + (sp[j] if d == 1 else 0); stp = ext - d * buf; tt = t[j] + pd.Timedelta(minutes=1)
                    if 0 < abs(e - stp) <= cap and not any(a <= tt.hour <= z for a, z in skip):
                        out.append(dict(t=tt, d=d, line=line, how='3green', e=e, stop=stp, A=A_, B=B_, C=C_, E=E_))
            j += 1
    return pd.DataFrame(out)
