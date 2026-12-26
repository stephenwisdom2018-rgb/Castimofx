"""Owner 26 Dec: 2 sides, no stop, ONLY on REVERSAL signals (not continuations). Continuation signals = normal plan trade
(its own stop/TP, unchanged). Reversal = the signal is against the recent move: entry in OUR good part of the range
(buy near the low / sell near the high). Ranges tested: last 4h, yesterday, last 24h; cut 25% / 50%. TP x1.5, 2026, 0.01."""
import sys, os, io, contextlib; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
F = float(os.environ.get('TPF', 1.5)); sys.argv = sys.argv[:1] + ['2026-12']
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    import research.both_sides as B
T0, mt, h, l, sp, c, take, p = B.T0, B.mt, B.h, B.l, B.sp, B.c, B.take, B.p; n = len(mt); R = B.RF.R
yr = take & (T0.t >= '2026-01-01').to_numpy()
POS = {}
for k in ('4h', 'prev day', '24h'):
    H, Lw = R[k]; Hv, Lv = H.reindex(T0.t).to_numpy(), Lw.reindex(T0.t).to_numpy()
    POS[k] = np.where(T0.d == 1, (T0.e - Lv) / (Hv - Lv), (Hv - T0.e) / (Hv - Lv))
grid = pd.date_range('2026-01-01', mt[-1], freq='30min'); gi = np.maximum(mt.searchsorted(grid).clip(max=n - 1) - 1, 0)
def run(rev, monthly=False):
    bank = np.zeros(len(grid)); flo = np.zeros(len(grid)); cnt = np.zeros(len(grid)); stuck = 0; tps = 0
    for i in np.nonzero(yr & ~rev)[0]:                         # continuation: normal plan trade
        b = np.searchsorted(grid, T0.out.iloc[i], 'right')
        if b < len(grid): bank[b:] += p[i]
    for i in np.nonzero(yr & rev)[0]:                          # reversal: 2 sides, no stop
        r = T0.iloc[i]; k0 = mt.searchsorted(r.t); td = (abs(r.tgt - r.e) if r.tgt == r.tgt else 40.0) * F
        for x in (1, -1):
            e = c[k0] + (sp[k0] if x == 1 else 0); tg = e + x * td; a = k0 + 1
            fav = h[a:] if x == 1 else l[a:] + sp[a:]; t = np.nonzero((fav >= tg) if x == 1 else (fav <= tg))[0]
            a2 = np.searchsorted(grid, r.t, 'right'); b2 = np.searchsorted(grid, mt[a + t[0]], 'right') if len(t) else len(grid)
            if b2 > a2: flo[a2:b2] += (c[gi[a2:b2]] - e) * x; cnt[a2:b2] += 1
            if b2 < len(grid): bank[b2:] += td - 0.1; tps += 1
            else: stuck += 1
    eq = bank + flo; dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()
    out = dict(rev_signals=int((yr & rev).sum()), tp=tps, banked=round(bank[-1]), floating=round(flo[-1]), equity=round(eq[-1]),
               lowest=round(eq.min()), drop=round(dd), max_open=int(cnt.max()))
    if monthly:
        S = pd.DataFrame({'bank': bank, 'flo': flo, 'eqv': eq, 'open': cnt}, index=grid); rows = []; prev = 0
        for mo, g in S.groupby(S.index.to_period('M')):
            rows.append((str(mo), round(g.bank.iloc[-1] - prev), round(g.flo.iloc[-1]), round(g.eqv.iloc[-1]), round(g.eqv.min()), int(g.open.iloc[-1]))); prev = g.bank.iloc[-1]
        print(pd.DataFrame(rows, columns=['month', 'banked_in_month', 'floating_end', 'equity', 'lowest_eq', 'open']).to_string(index=False))
    return out
if __name__ == '__main__':
    print('plan alone: +11,993 drop 389')
    for k in ('4h', 'prev day', '24h'):
        for cut in (0.25, 0.5):
            print(f'reversal = {k} range, entry in our {int(cut*100)}%:', run(POS[k] <= cut), flush=True)
    print('reversal = below/at range low only (pos<=0) 4h:', run(POS['4h'] <= 0), flush=True)
# RESULTS 26 Dec (2026, 0.01, TP x1.5): every reversal definition ends below zero: 4h 25% banked +42,079 floating -63,263 equity -21,185 drop 47,024; prev day 25% equity -44,526; 24h 25% -31,716; 50% cuts -82k..-98k. REJECTED: stuck sides still pile up on the 2026 trend.
