"""Owner 26 Dec: on every plan signal (confirm +$1, max 5 signals, 2026, 0.01 per order) open 1 instant order + 5 pending
LIMITS every $G against us (buy limits below / sell limits above). 3 ways:
 1) WITH STOP: common stop (plan stop, or $S beyond the last limit); each order its own TP $T (or plan TP); pendings cancel
    when the instant order closes.
 2) NO STOP: each order closes only at its own TP; pendings cancel when the instant order closes.
 3) BASKET: close every filled order when the basket is +$X (with or without a stop).
Floating counted every 30 min. Costs $0.10 per order."""
import sys, os, io, contextlib; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = sys.argv[:1] + ['2026-12']
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    import research.both_sides as B
T0, mt, h, l, sp, c, take = B.T0, B.mt, B.h, B.l, B.sp, B.c, B.take; n = len(mt)
SEL = np.nonzero(take & (T0.t >= '2026-01-01').to_numpy())[0]
ask_l = l + sp; ask_h = h + sp
def first(mask, off=0):
    w = np.nonzero(mask)[0]; return w[0] + off if len(w) else None
def sim(i, G, N, T, stop, S, X):
    r = T0.iloc[i]; x = int(r.d); e = r.e; k = mt.searchsorted(r.t)
    risk = r.risk if r.risk == r.risk and r.risk > 0 else 20.0
    td = abs(r.tgt - r.e) if r.tgt == r.tgt else 40.0
    # confirm +$1
    seg = (h[k:] >= e + 1) if x == 1 else (ask_l[k:] <= e - 1); k0 = first(seg, k)
    if k0 is None: return []
    E = e + x; Ls = E - x * G * np.arange(N + 1)
    SP = None if stop == 'none' else (E - x * risk if stop == 'plan' else E - x * (N * G + S))
    TP = td if T == 'plan' else T
    H = 3000
    while True:
        b = min(n, k0 + 1 + H); a = k0 + 1
        lo = l[a:b] if x == 1 else None
        fills = [k0] + [first((ask_l[a:b] <= L) if x == 1 else (h[a:b] >= L), a) for L in Ls[1:]]
        hitS = None if SP is None else first((l[a:b] <= SP) if x == 1 else (ask_h[a:b] >= SP), a)
        if X is None:                                              # own TP per order
            ex = []
            for j, (L, f) in enumerate(zip(Ls, fills)):
                if f is None: ex.append(None); continue
                tg = L + x * TP; ff = max(f, k0) + (0 if j == 0 else 1)
                t = first((h[ff:b] >= tg) if x == 1 else (ask_l[ff:b] <= tg), ff) if ff < b else None
                ex.append(t)
            e0 = ex[0]; s0 = hitS
            close0 = min([v for v in (e0, s0) if v is not None], default=None)
            if close0 is None and b < n: H *= 4; continue
            out = []
            for j, (L, f, t) in enumerate(zip(Ls, fills, ex)):
                if f is None or (j > 0 and (close0 is None or f >= close0) and not (close0 is None)): continue
                if j > 0 and close0 is not None and f >= close0: continue
                cand = [(t, TP - 0.1)] if t is not None else []
                if hitS is not None and hitS >= f: cand.append((hitS, (SP - L) * x - 0.1))
                cand = [z for z in cand if z[0] is not None]
                if not cand:
                    if b < n: break
                    out.append((f, None, L, x, None)); continue
                t2, pnl = min(cand, key=lambda z: z[0]); out.append((f, t2, L, x, pnl))
            else:
                return out
            H *= 4; continue
        # basket
        Fm = np.array([f if f is not None else 10**12 for f in fills]); idx = np.arange(a, b)
        pnl = np.zeros(b - a)
        for L, f in zip(Ls, Fm):
            if f < b: pnl += np.where(idx >= f, (c[a:b] - L) * x - (sp[a:b] if x == 1 else 0), 0)
        nfill = (Fm[None, :] <= idx[:, None]).sum(1); pnl -= 0.1 * nfill
        tb = first(pnl >= X, a); cl = min([v for v in (tb, hitS) if v is not None], default=None)
        if cl is None and b < n: H *= 4; continue
        out = []
        for L, f in zip(Ls, Fm):
            if f >= 10**12 or (cl is not None and f > cl): continue
            if cl is None: out.append((f, None, L, x, None)); continue
            px = SP if (hitS is not None and cl == hitS) else c[cl] - (sp[cl] if x == 1 else 0)
            out.append((f, cl, L, x, (px - L) * x - 0.1))
        return out
grid = pd.date_range('2026-01-01', mt[-1], freq='30min'); gi = np.maximum(mt.searchsorted(grid).clip(max=n - 1) - 1, 0)
def run(G=5, N=5, T='plan', stop='beyond', S=10, X=None):
    bank = np.zeros(len(grid)); flo = np.zeros(len(grid)); stuck = 0; cnt = 0; pos = []
    for i in SEL:
        for f, t, L, x, pnl in sim(i, G, N, T, stop, S, X):
            cnt += 1; a2 = np.searchsorted(grid, mt[f], 'right'); b2 = np.searchsorted(grid, mt[t], 'right') if t is not None else len(grid)
            if b2 > a2: flo[a2:b2] += (c[gi[a2:b2]] - L) * x
            if t is None: stuck += 1
            else:
                if b2 < len(grid): bank[b2:] += pnl
                pos.append(pnl)
    eq = bank + flo; dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max(); P = np.array(pos)
    return dict(orders=cnt, win=round(100 * (P > 0).mean()), banked=round(bank[-1]), floating=round(flo[-1]), year=round(eq[-1]), stuck=stuck,
                lowest=round(eq.min()), drop=round(dd), PF=round(P[P > 0].sum() / max(1e-9, -P[P < 0].sum()), 2))
if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    print('plan alone: +11,993 drop 389', flush=True)
    tests = []
    for G in (3, 5):
        for T in ('plan', 10):
            tests += [(f'1 stop=plan     gap ${G} TP {T}', dict(G=G, T=T, stop='plan')),
                      (f'1 stop=last+$10 gap ${G} TP {T}', dict(G=G, T=T, stop='beyond', S=10)),
                      (f'2 NO stop       gap ${G} TP {T}', dict(G=G, T=T, stop='none'))]
        for X in (10, 20, 30, 50):
            tests += [(f'3 basket ${X} stop=last+$10 gap ${G}', dict(G=G, X=X, stop='beyond', S=10)),
                      (f'3 basket ${X} stop=plan gap ${G}', dict(G=G, X=X, stop='plan')),
                      (f'3 basket ${X} NO stop gap ${G}', dict(G=G, X=X, stop='none'))]
    for lab, kw in tests: print(lab, run(**kw), flush=True)
# RESULTS 26 Dec (2026, 0.01 per order, drop WITH floating). Same-sim single order (N=0): +10,366 drop 687 (PF 1.59).
#  1) stop=plan, TP plan: gap $5 +28,753 drop 2,029 PF 1.74; gap $3 +35,284 drop 2,757. Stop $10 beyond last limit: worse (+20.9k, drop 4.0k).
#     TP $10: +3.7k..+5.2k. -> same profit per $ of drop as 1 order (just more lots).
#  2) NO stop: always below zero with floating (-7k .. -307k, drop 58k..498k).
#  3) basket stop=plan: $10 +3,976 drop 559 | $30 +8,123 drop 848 | $50 +11,008 drop 953 (gap $5). Basket no stop: drop 39k-120k.
