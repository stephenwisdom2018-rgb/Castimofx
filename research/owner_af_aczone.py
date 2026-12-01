"""Owner (1 Dec 2026): after E, wait for the pullback to reach the A-C zone (between the A low and the C low, below B)
and BUY there (SELL mirrors). Entries tried: limit at A, limit at the A-C middle, or a CHOCH (close above the last 5
highs) after price entered the zone. Stop $3 under C (cancel if C breaks first), or fixed $30. Only inside 24 h from E,
skip 12-15. Same structure rules as the best combo (M1 RSI 35/65 swings, C >= $3 beyond A, E beyond B)."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_af_more as M, research.owner_af_run as R, research.owner_af_ideas as I, research.owner_levels as O

def entries(m1, S, E, mode='A', ac_min=3.0, n=5, stop='C', buf=3.0):
    b = O.bars(m1, 1); sw, r = M.swings(b, 35, 65); o, h, l, c = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c'))
    sp = m1.sp.reindex(b.index).fillna(0).to_numpy(); t = b.index; out = []; S, E = pd.Timestamp(S), pd.Timestamp(E)
    for k in range(3, len(sw)):
        A_, B_, C_, E_ = sw[k - 3], sw[k - 2], sw[k - 1], sw[k]; d = 1 if E_[0] == 'high' else -1
        ok = (A_[0] == 'low' and C_[1] < A_[1] - ac_min and E_[1] > B_[1]) if d == 1 else (A_[0] == 'high' and C_[1] > A_[1] + ac_min and E_[1] < B_[1])
        if not ok or not (S <= E_[2] < E): continue
        a, cc = A_[1], C_[1]; lvl = a if mode == 'A' else (a + cc) / 2
        j = t.searchsorted(E_[2]) + 1; jend = t.searchsorted(E_[2] + pd.Timedelta(hours=24)); inz = False
        while j < min(jend, len(t)):
            if mode in ('A', 'mid'):
                if (d == 1 and l[j] + sp[j] <= lvl) or (d == -1 and h[j] >= lvl):
                    px = min(lvl, o[j] + sp[j]) if d == 1 else max(lvl, o[j]); jj = j; break
            else:                                                    # CHOCH inside the zone
                if (d == 1 and l[j] <= a) or (d == -1 and h[j] >= a): inz = True
                if inz and ((d == 1 and c[j] > h[j - n:j].max()) or (d == -1 and c[j] < l[j - n:j].min())):
                    px = c[j] + (sp[j] if d == 1 else 0); jj = j + 1; break
            if (d == 1 and l[j] < cc) or (d == -1 and h[j] > cc): j = len(t); break
            j += 1
        else: continue
        if j >= len(t) or 12 <= t[min(jj, len(t) - 1)].hour <= 15: continue
        stp = (cc - d * buf) if stop == 'C' else px - d * 30
        if (px - stp) * d <= 0: continue
        out.append(dict(t=t[min(jj, len(t) - 1)], d=d, line=lvl, how='AC ' + mode, e=px, stop=stp, A=A_, B=B_, C=C_, E=E_))
    return pd.DataFrame(out)

if __name__ == '__main__':
    for f, S, E in (('data/XAUUSDb_M1_2025-12_2026-11.csv', '2026-01-05', '2026-11-26'), ('data/XAUUSDb_M1_2025-01_2025-08.csv', '2025-01-07', '2025-08-01')):
        m = I.load(f)
        for mode in ('A', 'mid', 'choch'):
            for stp in ('C', '30'):
                st = entries(m, S, E, mode=mode, stop=stp); t = R.sim(m, st, sl=30, trail=10, arm=20)
                may = t[(t.t >= '2026-05-01') & (t.t < '2026-06-01')]
                print(S[:4], f'zone entry {mode:5s} stop {stp:2s}', R.stats(t), 'median risk', round((st.e - st.stop).abs().median(), 1),
                      'May', round(may.pnl.sum()) if len(may) else '')
