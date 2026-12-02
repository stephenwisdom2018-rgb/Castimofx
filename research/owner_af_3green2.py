"""Owner (2 Dec 2026) rule set "3G-F" (BUY; SELL mirrors), main A-B-C-E shapes (M1 RSI 35/65, C >= $3 beyond A):
 - RSI must reach <= 30 in the pullback from E first. If price reaches B before that: no buy, wait.
 - After RSI is met: when price is at B and 3 GREEN candles close ABOVE the MA10 -> BUY at the 3rd close.
 - STOP = $1 under the lowest low since E (first time: the recent low of the pullback; after an F: under F; after
   more stops: under the newest lowest low).
 - Stopped out -> wait for price to come back to B and 3 greens again -> buy again (new stop under the new lowest low).
 - A winning trade ends the shape. Window 24 h from E. cancel_c: stop looking when price breaks C.
 Exit: trail $15 after +$15. One trade at a time. 0.01, $0.10 cost."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_af_more as M, research.owner_levels as O, research.owner_af_run as R

def candidates(m1, S, E, lo=35, hi=65, ac_min=3.0, tol=2.0, buf=1.0, cancel_c=True, skip=((12, 15),), max_h=24):
    b = O.bars(m1, 1); sw, r = M.swings(b, lo, hi)
    o, h, l, c, ma = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c', 'ma')); t = b.index
    sp = m1.sp.reindex(t).fillna(0).to_numpy(); out = []; S, E = pd.Timestamp(S), pd.Timestamp(E); sid = 0
    for k in range(3, len(sw)):
        A_, B_, C_, E_ = sw[k - 3], sw[k - 2], sw[k - 1], sw[k]; d = 1 if E_[0] == 'high' else -1
        ok = (A_[0] == 'low' and C_[1] < A_[1] - ac_min and E_[1] > B_[1]) if d == 1 else (A_[0] == 'high' and C_[1] > A_[1] + ac_min and E_[1] < B_[1])
        if not ok or not (S <= E_[2] < E): continue
        sid += 1; line = B_[1]; j0 = t.searchsorted(E_[2]) + 1; j = j0 + 2; jend = t.searchsorted(E_[2] + pd.Timedelta(hours=max_h)); rs = False
        while j < min(jend, len(t) - 1):
            if cancel_c and ((d == 1 and l[j] < C_[1]) or (d == -1 and h[j] > C_[1])): break
            if (d == 1 and r[j - 1] <= 30) or (d == -1 and r[j - 1] >= 70): rs = True
            g = range(j - 2, j + 1)
            if rs and all((c[q] - o[q]) * d > 0 and (c[q] - ma[q]) * d > 0 for q in g):
                lo3 = min(l[q] for q in g) if d == 1 else max(h[q] for q in g); hi3 = max(h[q] for q in g) if d == 1 else min(l[q] for q in g)
                at_b = (lo3 <= line + tol and hi3 >= line - tol) if d == 1 else (lo3 >= line - tol and hi3 <= line + tol)
                if at_b:
                    ext = l[j0:j + 1].min() if d == 1 else h[j0:j + 1].max()       # lowest low since E (F or deeper)
                    e = c[j] + (sp[j] if d == 1 else 0); stp = ext - d * buf; tt = t[j] + pd.Timedelta(minutes=1)
                    if (e - stp) * d > 0 and not any(a <= tt.hour <= z for a, z in skip):
                        out.append(dict(t=tt, d=d, line=line, how='3G-F', e=e, stop=stp, sid=sid, A=A_, B=B_, C=C_, E=E_))
            j += 1
    return pd.DataFrame(out)

def run(m1, cand, trail=15.0, arm=15.0, win_ends=True, tries=99, hours=24):
    """one trade at a time; a shape is finished after a winning trade; after a stop the shape's next 3-green entry may trade."""
    rows = []; busy = pd.Timestamp(0); done = set()
    for r in cand.sort_values('t').itertuples():
        if r.t <= busy or r.sid in done: continue
        if (r.t - r.E[2]).total_seconds() > hours * 3600: continue
        if sum(1 for q in rows if q['sid'] == r.sid) >= tries: continue
        x = R.sim(m1, cand.loc[[r.Index]], sl=1e6, trail=trail, arm=arm)
        if not len(x): continue
        q = x.iloc[0]; rows.append(dict(t=r.t, out=q.out, pnl=q.pnl, worst=q.worst, sid=r.sid, risk=abs(r.e - r.stop))); busy = q.out
        if win_ends and q.pnl > 0: done.add(r.sid)
    return pd.DataFrame(rows)
