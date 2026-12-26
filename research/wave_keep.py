"""Owner 26 Dec: NO stop. Trades come in WAVES (a run of same-direction trades). A new wave does NOT close the opposite
side at once; when a new wave starts, the opposite side keeps only its LATEST wave and its older waves are closed:
B1, S1 (keep B1), B2 (keep S1), S2 -> close B1, B3 -> close S1, ... Trades also close at their own target. Final version
list (no legs, confirm +$1). Floating equity hourly. 0.01, 2026."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import research.bigger_tp as BT, research.late_entry as L
T0 = BT.T0.copy(); mt, h, l, sp, c = BT.mt, BT.h, BT.l, BT.sp, BT.m.c.to_numpy(); n = len(mt)
p, take = L.apply(X=1); T = T0[take].reset_index(drop=True); T['pnl'] = p[take]
def own_exit(r):
    if r.pnl > 0: return r.out, r.pnl
    td = 40.0 if r.eng == 'm5' or np.isnan(r.tgt) else abs(r.tgt - r.e); a = mt.searchsorted(r.t) + 1
    fav = (h[a:] - r.e) if r.d == 1 else (r.e - (l[a:] + sp[a:])); hit = np.nonzero(fav >= td)[0]
    if len(hit): return mt[a + hit[0]], (0.0 if r.eng == 'm5' else td - 0.1)
    return mt[n - 1], (c[n - 1] - r.e) * r.d - (sp[n - 1] if r.d == -1 else 0)
OWN = [own_exit(r) for r in T.itertuples()]
def px(k, d): return c[k] if d == 1 else c[k] + sp[k]
def run(cap):
    open_ = []; rows = []; wave = 0; last_d = 0
    for j, r in enumerate(T.itertuples()):
        still = []
        for q in open_:
            if q['out'] <= r.t: rows.append(q)
            else: still.append(q)
        open_ = still
        if r.d != last_d:                       # a new wave starts
            wave += 1; last_d = r.d
            opp = [q for q in open_ if q['d'] != r.d]
            if opp:
                keep_w = max(q['w'] for q in opp); k = mt.searchsorted(r.t)
                for q in opp:
                    if q['w'] < keep_w:
                        rows.append(dict(q, out=r.t, pnl=(px(k, q['d']) - q['e']) * q['d'] - 0.1, why='wave')); open_.remove(q)
        if len(open_) >= cap: continue
        o, pl = OWN[j]; open_.append(dict(t=r.t, out=o, pnl=pl, d=r.d, e=r.e, w=wave, why='own'))
    rows += open_
    K = pd.DataFrame(rows)
    hours = pd.date_range('2026-01-02', mt[-1], freq='1h'); hi = mt.searchsorted(hours).clip(max=n - 1); eq = np.zeros(len(hours))
    for q in K.itertuples():
        a, b = np.searchsorted(hours, q.t), np.searchsorted(hours, q.out)
        if b > a: eq[a:b] += (c[hi[a:b]] - q.e) * q.d
        eq[b:] += q.pnl
    dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max(); mo = K.groupby(pd.to_datetime(K.out).dt.to_period('M')).pnl.sum()
    gp, gl = K.pnl[K.pnl > 0].sum(), -K.pnl[K.pnl < 0].sum()
    return K, dict(net=round(K.pnl.sum()), trades=len(K), win=round(100 * (K.pnl > 0).mean()), PF=round(gp / gl, 2), closed_by_wave=int((K.why == 'wave').sum()),
                   still_open=int((pd.to_datetime(K.out) == mt[-1]).sum()), worst_trade=round(K.pnl.min()), drop_with_floating=round(dd), months=[round(v) for v in mo])
if __name__ == '__main__':
    for cap in (5, 10, 999):
        K, s = run(cap); print(f'max open {cap}:', s, flush=True)
        if cap == 5: K.to_csv('research/wave_keep_2026.csv', index=False)
# RESULT 26 Dec (0.01): max 5 -319 (PF 0.99, drop w/ floating $3,240, worst trade -$563); max 10 +1,668 (drop $3,773); no cap +1,265 (drop $3,616); 5-6 red months each. Rejected (stops: +11,993, drop $389).
