"""Owner (1 Dec 2026), option B: after the BUY at the B line works, LET IT RUN (bigger target) instead of closing early.
A-F setups from owner_af_more (M1, RSI 35/65, skip hours, C >= $5 beyond A; first entries). Entry = the B line, stop $sl.
Exits: fixed target $tp, or 'trail': after +$arm move the stop to break-even, then trail $trail behind the best price.
One trade at a time, 0.01 ($1 per $1), $0.10 cost, spread on sells' exits/entries handled by bid/ask (sp)."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.apostle as A, research.owner_af_more as M

def sim(m1, st, sl=20.0, tp=20.0, trail=None, arm=20.0, comm=0.10, half=None, atr=None, ref=10.0, clip=(0.6, 1.6), add_at=None, add_slip=0.0):
    """add_at=X: PYRAMID - when the trade is +$X, add a second 0.01 at that price; it closes with the first one.
    atr (Series of M15 average range): scale the $ stop / target / trail / arm by atr_at_entry / ref (clipped)."""
    sl0, tp0, tr0, arm0 = sl, tp, trail, arm
    """half=X: close HALF at +$X and move the stop to break-even; the other half follows the normal exit."""
    mh, ml, ms, mt = m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.index; busy = pd.Timestamp(0); rows = []
    mo = m1.o.to_numpy()
    st = st.sort_values('t', kind='stable')                 # earliest entry first (setups come in E order)
    for r in st.itertuples():
        if r.t <= busy: continue
        if atr is not None:
            f = float(np.clip(atr.asof(r.t) / ref, *clip)) if not np.isnan(atr.asof(r.t)) else 1.0
            sl, tp, arm = sl0 * f, tp0 * f, arm0 * f; trail = None if tr0 is None else tr0 * f
        d = r.d; e = r.e; j = mt.searchsorted(r.t); stop = e - d * sl
        if 'stop' in st.columns and not np.isnan(r.stop): stop = r.stop                # per-trade stop (e.g. under F)
        best = e; worst = 0.0; k = j; banked = 0.0; added = None; worst2 = 0.0
        while k < len(mt):
            if k == j:                                     # entry bar: only the stop can hit (conservative)
                lo = ml[j] if d == 1 else mh[j] + ms[j]
                if (d == 1 and lo <= stop) or (d == -1 and lo >= stop): px = stop; break
                k += 1; continue
            hi, lo = (mh[k], ml[k]) if d == 1 else (ml[k] + ms[k], mh[k] + ms[k])   # sell side uses ask
            if (d == 1 and lo <= stop) or (d == -1 and lo >= stop): px = stop; break
            worst = min(worst, (lo - e) * d)
            if added is not None: worst2 = min(worst2, (lo - added) * d)
            if half is not None and not banked and (hi - e) * d >= half:
                banked = 0.5 * half; stop = max(stop, e) if d == 1 else min(stop, e)
            if trail is None and (hi - e) * d >= tp: px = e + d * tp; break
            if trail is not None:
                best = max(best, hi) if d == 1 else min(best, hi)
                if add_at is not None and added is None and (best - e) * d >= add_at:
                    # real fill: if the candle OPENED beyond +add_at (gap / spike) the add gets the open price,
                    # plus `add_slip` $ (market order). (1 Dec: MT5 showed adds far beyond +$15 on spikes)
                    op = mo[k] + (ms[k] if d == 1 else 0)
                    added = (max(e + add_at, op) if d == 1 else min(e - add_at, op)) + d * add_slip
                if (best - e) * d >= arm: stop = max(stop, e, best - trail) if d == 1 else min(stop, e, best + trail)
            k += 1
        else: break
        pnl = ((px - e) * d * (0.5 if banked else 1.0)) + banked - comm
        if added is not None: pnl += (px - added) * d - comm; worst += worst2      # both positions' worst (conservative)
        rows.append(dict(t=r.t, out=mt[k], pnl=pnl, worst=worst)); busy = mt[k]
    return pd.DataFrame(rows)

def stats(t):
    eq = t.pnl.cumsum().to_numpy(); base = np.r_[0, eq][:-1]; peak = np.maximum.accumulate(np.r_[0, eq])[:-1]
    return dict(trades=len(t), win=round(100 * (t.pnl > 0).mean()), net=round(t.pnl.sum()), min_bal=round((peak - (base + t.worst)).max()))

if __name__ == '__main__':
    for f, S, E in (('data/XAUUSDb_M1_2025-12_2026-11.csv', '2026-01-05', '2026-11-26'), ('data/XAUUSDb_M1_2025-01_2025-08.csv', '2025-01-07', '2025-08-01')):
        A.FILE = f; m1 = A.load(); st = M.setups(m1, S, E, lo=35, hi=65)
        for kw in (dict(tp=20), dict(tp=30), dict(tp=40), dict(tp=60), dict(tp=80), dict(trail=20), dict(trail=30), dict(trail=15, arm=15)):
            print(S[:4], kw, stats(sim(m1, st, **kw)))
