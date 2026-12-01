"""Owner (1 Dec 2026): when the pullback after E reaches the A-C zone, BUY on the next BREAKOUT OF A HIGH (SELL mirror):
  hiN = break of the highest high of the last N M1 candles (N = 15 / 30 / 60), after price entered the zone
  B   = price breaks back above the B line
  E   = price breaks above E
Stop $3 under the lowest low since the zone was reached, or fixed $30. Window 24 h from E (48 h tried too).
cancel_c: stop looking if price breaks C before the breakout."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_af_more as M, research.owner_af_run as R, research.owner_af_ideas as I, research.owner_levels as O

def entries(m1, S, E, kind='hi15', stop='low', cancel_c=True, hours=24, ac_min=3.0, buf=3.0, lo=35, hi=65):
    b = O.bars(m1, 1); sw, r = M.swings(b, lo, hi); o, h, l, c = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c'))
    sp = m1.sp.reindex(b.index).fillna(0).to_numpy(); t = b.index; out = []; S, E = pd.Timestamp(S), pd.Timestamp(E)
    for k in range(3, len(sw)):
        A_, B_, C_, E_ = sw[k - 3], sw[k - 2], sw[k - 1], sw[k]; d = 1 if E_[0] == 'high' else -1
        ok = (A_[0] == 'low' and C_[1] < A_[1] - ac_min and E_[1] > B_[1]) if d == 1 else (A_[0] == 'high' and C_[1] > A_[1] + ac_min and E_[1] < B_[1])
        if not ok or not (S <= E_[2] < E): continue
        a, cc = A_[1], C_[1]; j = t.searchsorted(E_[2]) + 1; jend = t.searchsorted(E_[2] + pd.Timedelta(hours=hours))
        jz = None; ext = None; got = None
        while j < min(jend, len(t)):
            if jz is None:
                if (d == 1 and l[j] <= a) or (d == -1 and h[j] >= a): jz = j; ext = l[j] if d == 1 else h[j]
                j += 1; continue
            if cancel_c and ((d == 1 and l[j] < cc) or (d == -1 and h[j] > cc)): break
            if kind.startswith('hi'):
                N = int(kind[2:]); lvl = (h[j - N:j].max() if d == 1 else l[j - N:j].min())
            else: lvl = B_[1] if kind == 'B' else E_[1]
            if j - jz >= 1 and ((d == 1 and h[j] + sp[j] > lvl) or (d == -1 and l[j] < lvl)):
                px = max(lvl, o[j] + sp[j]) if d == 1 else min(lvl, o[j]); got = j; break
            ext = min(ext, l[j]) if d == 1 else max(ext, h[j]); j += 1
        if got is None or 12 <= t[got].hour <= 15: continue
        stp = (ext - d * buf) if stop == 'low' else px - d * 30
        if (px - stp) * d <= 0: continue
        out.append(dict(t=t[got], d=d, line=lvl, how='AC break ' + kind, e=px, stop=stp, A=A_, B=B_, C=C_, E=E_))
    return pd.DataFrame(out)

if __name__ == '__main__':
    for f, S, E in (('data/XAUUSDb_M1_2025-12_2026-11.csv', '2026-01-05', '2026-11-26'), ('data/XAUUSDb_M1_2025-01_2025-08.csv', '2025-01-07', '2025-08-01')):
        m = I.load(f)
        for kind in ('hi15', 'hi30', 'hi60', 'B', 'E'):
            for stp in ('low', '30'):
                for cc in (True, False):
                    st = entries(m, S, E, kind=kind, stop=stp, cancel_c=cc)
                    if not len(st): print(S[:4], kind, stp, cc, 'none'); continue
                    t = R.sim(m, st, sl=30, trail=10, arm=20); may = t[(t.t >= '2026-05-01') & (t.t < '2026-06-01')]
                    print(S[:4], f'break {kind:4s} stop {stp:3s} cancel@C {cc!s:5s}', R.stats(t), 'risk', round((st.e - st.stop).abs().median(), 1),
                          'May', round(may.pnl.sum()) if len(may) else '')
