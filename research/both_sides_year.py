"""Owner 26 Dec: both sides on every plan signal, NO stop, TP = F x plan TP (M5: $40 x F), full 2026 (to 23 Dec), 0.01.
Month by month: banked, floating at month end, equity (banked + floating), lowest equity, stuck sides."""
import sys, os, io, contextlib; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
F = float(sys.argv[1]) if len(sys.argv) > 1 else 1.5; sys.argv = sys.argv[:1] + ['2026-12']
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    import research.both_sides as B
T0, mt, h, l, sp, c, take = B.T0, B.mt, B.h, B.l, B.sp, B.c, B.take; n = len(mt)
sel = np.nonzero(take & (T0.t >= '2026-01-01').to_numpy())[0]
legs = []
for i in sel:
    r = T0.iloc[i]; k0 = mt.searchsorted(r.t); td = (abs(r.tgt - r.e) if r.tgt == r.tgt else 40.0) * F
    for x in (1, -1):
        e = c[k0] + (sp[k0] if x == 1 else 0); tg = e + x * td; a = k0 + 1
        fav = h[a:] if x == 1 else l[a:] + sp[a:]; t = np.nonzero((fav >= tg) if x == 1 else (fav <= tg))[0]
        legs.append((r.t, x, e, td, mt[a + t[0]] if len(t) else pd.NaT))
Lg = pd.DataFrame(legs, columns=['t', 'x', 'e', 'td', 'out'])
grid = pd.date_range('2026-01-01', mt[-1], freq='30min'); gi = mt.searchsorted(grid).clip(max=n - 1); gi = np.maximum(gi - 1, 0)
bank = np.zeros(len(grid)); flo = np.zeros(len(grid)); cnt = np.zeros(len(grid))
for q in Lg.itertuples():
    a = np.searchsorted(grid, q.t, 'right'); b = np.searchsorted(grid, q.out, 'right') if q.out == q.out else len(grid)
    if b > a: flo[a:b] += (c[gi[a:b]] - q.e) * q.x - (sp[gi[a:b]] if q.x == 1 else 0) * 0; cnt[a:b] += 1
    if b < len(grid): bank[b:] += q.td - 0.1
eq = bank + flo; S = pd.DataFrame({'bank': bank, 'flo': flo, 'eqv': eq, 'open': cnt}, index=grid)
rows = []
for mo, g in S.groupby(S.index.to_period('M')):
    rows.append((str(mo), round(g.bank.iloc[-1]), round(g.flo.iloc[-1]), round(g.eqv.iloc[-1]), round(g.eqv.min()), int(g.open.iloc[-1]), int(g.open.max())))
print(f'TP x{F}  (cumulative from 1 Jan)'); print(pd.DataFrame(rows, columns=['month', 'banked', 'floating', 'equity', 'lowest_eq', 'open_end', 'open_max']).to_string(index=False))
dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()
print(dict(signals=len(sel), legs=len(Lg), tp=int(Lg.out.notna().sum()), banked=round(bank[-1]), floating=round(flo[-1]), equity=round(eq[-1]),
           lowest_equity=round(eq.min()), drop=round(dd), worst_floating=round(flo.min()), max_open=int(cnt.max()), plan_alone=11993))
# FULL 2026 x1.5 (0.01): banked +189,468 but floating -382,083 (500 sides stuck, max 504 open) -> equity -192,614; lowest equity -276,735 (Nov); drop 309,604. Jan already -63,316 lowest. REJECTED as is: stuck sides on big gold trends never come back.
