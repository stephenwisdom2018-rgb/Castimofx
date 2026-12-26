"""Owner 26 Dec: on EVERY signal of our plan open BOTH sides (buy + sell, same price), NO stop loss; each leg closes only at
its own target (the signal's target distance; M5: $40). Legs still open at the month end are shown with their floating.
Usage: python research/both_sides_nostop.py 2026-12"""
import sys, os, io, contextlib; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
M = sys.argv[1] if len(sys.argv) > 1 else '2026-12'; sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    import research.both_sides as B
T0, mt, h, l, sp, c = B.T0, B.mt, B.h, B.l, B.sp, B.c; n = len(mt)
M0 = pd.Timestamp(M); M1 = min(M0 + pd.offsets.MonthBegin(1), mt[-1]); kend = mt.searchsorted(M1) - 1
def run(F=1.0, fixed=None):
    legs = []
    for i in np.nonzero(B.inM)[0]:
        r = T0.iloc[i]; k0 = mt.searchsorted(r.t); td = abs(r.tgt - r.e) if r.tgt == r.tgt else 40.0
        td = fixed if fixed else td * F
        for x in (1, -1):
            e = c[k0] + (sp[k0] if x == 1 else 0); tg = e + x * td; a = k0 + 1
            fav = h[a:] if x == 1 else l[a:] + sp[a:]; t = np.nonzero((fav >= tg) if x == 1 else (fav <= tg))[0]
            legs.append(dict(t=r.t, x=x, e=e, td=td, out=mt[a + t[0]] if len(t) else None))
    Lg = pd.DataFrame(legs)
    closed = Lg[Lg.out.notna() & (Lg.out <= mt[kend])]; still = Lg[~Lg.index.isin(closed.index)]
    fl_end = ((c[kend] - still.e) * still.x - np.where(still.x == -1, sp[kend], 0)).sum()
    hours = pd.date_range(M0, mt[kend], freq='30min'); hi = mt.searchsorted(hours).clip(max=n - 1); eq = np.zeros(len(hours))
    for q in Lg.itertuples():
        a = np.searchsorted(hours, q.t); b = np.searchsorted(hours, q.out) if q.out is not None and q.out <= mt[kend] else len(hours)
        if b > a: eq[a:b] += (c[hi[a:b]] - q.e) * q.x
        if b < len(hours): eq[b:] += q.td - 0.1
    return dict(profit_taken=round((closed.td - 0.1).sum()), double_tp=int(Lg.groupby('t').out.apply(lambda s: s.notna().all() and (s <= mt[kend]).all()).sum()),
                stuck=len(still), floating_end=round(fl_end), result=round((closed.td - 0.1).sum() + fl_end),
                lowest=round(eq.min()), drop=round((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()))
if __name__ == '__main__':
    for lab, kw in (('x0.5', dict(F=0.5)), ('x1 (plan TP)', dict(F=1)), ('x1.5', dict(F=1.5)), ('x2', dict(F=2)), ('x3', dict(F=3)),
                    ('$10', dict(fixed=10)), ('$20', dict(fixed=20)), ('$30', dict(fixed=30)), ('$50', dict(fixed=50))):
        print(M, lab, run(**kw), flush=True)
# DEC 2026 (0.01): 137 signals -> 274 legs, 230 took profit (+6,908), 78 signals both legs TP; 44 legs stuck at the month end floating -2,768 -> +4,140 with floating; worst equity -855, drop 1,679 (plan alone +335, drop 327).
# TP test DEC 2026: x0.5 +2,610 drop 726 | x1 +4,140 drop 1,679 | x1.5 +5,022 drop 2,098 | x2 +4,416 drop 2,723 | x3 +4,011 | $10 +2,130 drop 613 (11 stuck) | $20 +3,012 | $30 +4,144 | $50 +3,906. Bigger TP = MORE stuck, more floating.
