"""Owner (4 Dec 2026, A-F drawing): A low RSI<=30, B high RSI>=70 (line B), C lower than A (RSI<=30),
price breaks up over B to E (RSI>=70), pull back F (RSI<=30), then BUY when price goes back up to the E high.
SELL = mirror.
OWNER CHOICE 4 Dec: SIMPLE version (abc=False) = E (RSI>=68) -> pull back F (RSI<=32) -> back to E; stop $1 beyond F
(max $20), trail $15: 2026 +$1,591 at 0.01 (721 trades, 56% win, min bal $208). $10 fixed stop: +$676 (rejected). Swings confirmed by RSI crossing the other level (no look-ahead): E is known at the bar RSI hits 30
(= start of F). F = lowest low from then to the entry. Stop $1 under F, capped `cap` $. One entry per shape."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import pandas as pd
import research.owner_levels as O, research.owner_af_ideas as I, research.owner_af_run as R
from research.owner_abcd import swings_conf

def entries(m1, S, E, lo=32, hi=68, cap=20.0, max_h=8, abc=False, second=False, tf=1, piv=0):  # piv=N: 'higher high' vs the last price pivot (N bars each side), not the RSI swing; tf=5: shapes on M5, entry refined to the M1 bar that touches E  # second=True: E must have taken out the previous high (owner option 2)  # abc=True: also need C beyond A, E beyond B   # owner chart 1 Dec: RSI 32/68
    b = O.bars(m1, tf); sw = swings_conf(b, lo, hi); t = b.index
    H_, L_ = b.h.to_numpy(), b.l.to_numpy(); ph, pl = [], []          # price pivots (idx, price), known at idx+piv
    if piv:
        for i in range(piv, len(b) - piv):
            if H_[i] == H_[i - piv:i + piv + 1].max(): ph.append((i, H_[i]))
            if L_[i] == L_[i - piv:i + piv + 1].min(): pl.append((i, L_[i]))
    def last_piv(lst, before):
        v = None
        for i, x in lst:
            if i + piv >= before: break
            v = x
        return v
    mt, mh1, ml1, ms1, mo1 = m1.index, m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.o.to_numpy()
    o, h, l = b.o.to_numpy(), b.h.to_numpy(), b.l.to_numpy(); sp = m1.sp.reindex(t).fillna(0).to_numpy()
    S, E = pd.Timestamp(S), pd.Timestamp(E); out = []
    for k in range(3, len(sw)):
        A_, B_, C_, E_ = sw[k - 3], sw[k - 2], sw[k - 1], sw[k]
        d = 1 if A_[0] == 'low' else -1
        if second and not piv and d * (E_[1] - B_[1]) <= 0: continue
        if piv:
            pv = last_piv(ph if d == 1 else pl, E_[2])
            if pv is None or d * (E_[1] - pv) <= 0: continue          # E must take out the last price high (low)                   # E broke the previous high (B = high before)
        if abc and (d * (A_[1] - C_[1]) <= 0 or d * (E_[1] - B_[1]) <= 0): continue   # C beyond A, E beyond B
        lvl, j = E_[1], E_[3] + 1
        end = t.searchsorted(t[E_[3]] + pd.Timedelta(hours=max_h)); f = None
        for i in range(j, min(end, len(t))):
            hit = (h[i] + sp[i] >= lvl) if d == 1 else (l[i] <= lvl)
            if hit and f is not None:
                if not (S <= t[i] < E): break
                e = max(lvl, o[i] + sp[i]) if d == 1 else min(lvl, o[i]); te = t[i]
                if tf > 1:                                                   # first M1 bar inside this bar that touches E
                    for q in range(mt.searchsorted(t[i]), mt.searchsorted(t[i] + pd.Timedelta(minutes=tf))):
                        if (mh1[q] + ms1[q] >= lvl) if d == 1 else (ml1[q] <= lvl):
                            te = mt[q]; e = max(lvl, mo1[q] + ms1[q]) if d == 1 else min(lvl, mo1[q]); break
                stp = f - 1.0 if d == 1 else f + 1.0
                if abs(e - stp) > cap: stp = e - d * cap
                out.append(dict(t=te, d=d, e=e, stop=stp, A=A_[1], B=B_[1], C=C_[1], E=lvl, F=f)); break
            f = (l[i] if f is None else min(f, l[i])) if d == 1 else (h[i] if f is None else max(f, h[i]))
            if d * (C_[1] - f) >= 0: break                               # F went past C -> shape broken
    return pd.DataFrame(out)

if __name__ == '__main__':
    m = I.load('data/XAUUSDb_M1_2025-12_2026-11.csv')
    S, E = os.environ.get('S', '2026-01-01'), os.environ.get('E', '2026-02-01')
    st = entries(m, S, E)
    print('entries', len(st), 'buys', int((st.d == 1).sum()) if len(st) else 0)
    for nm, kw in (('tp 10', dict(sl=30, tp=10)), ('tp 15', dict(sl=30, tp=15)), ('tp 20', dict(sl=30, tp=20)),
                   ('trail 15', dict(sl=30, tp=999, trail=15, arm=15))):
        r = R.sim(m, st, **kw); print(nm, R.stats(r), flush=True)

def entries_piv(m1, S, E, tf=5, piv=3, hi=68, lo=32, hh=True, cap=20.0, max_h=8):
    """Owner charts 2-3 Dec (M5): E = price pivot high (piv bars each side) with RSI >= hi at it, higher than the last
    pivot high (hh); pull back with ANY RSI; BUY when price is back at E. Sell = mirror (RSI <= lo, lower low).
    E is known piv bars after it; stop $1 under the pull back low, capped `cap`."""
    import research.owner_af_more as M
    b = O.bars(m1, tf); t = b.index; o, h, l = b.o.to_numpy(), b.h.to_numpy(), b.l.to_numpy()
    r = M.W.rsi(b.c.to_numpy()); sp = m1.sp.reindex(t).fillna(0).to_numpy()
    mt, mh1, ml1, ms1, mo1 = m1.index, m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.o.to_numpy()
    S, E = pd.Timestamp(S), pd.Timestamp(E); out = []; last = {1: None, -1: None}
    for i in range(max(piv, 20), len(b) - piv):
        for d in (1, -1):
            x = h if d == 1 else l; w = x[i - piv:i + piv + 1]
            if x[i] != (w.max() if d == 1 else w.min()): continue
            prev = last[d]; last[d] = x[i]
            rr = r[i - piv:i + 1]
            if (d == 1 and rr.max() < hi) or (d == -1 and rr.min() > lo): continue
            if hh and (prev is None or d * (x[i] - prev) <= 0): continue
            lvl, j = x[i], i + piv + 1; end = t.searchsorted(t[i] + pd.Timedelta(hours=max_h))
            f = (l[i + 1:j].min() if d == 1 else h[i + 1:j].max())
            for k in range(j, min(end, len(t))):
                if (h[k] + sp[k] >= lvl) if d == 1 else (l[k] <= lvl):
                    if not (S <= t[k] < E): break
                    te, e = t[k], (max(lvl, o[k] + sp[k]) if d == 1 else min(lvl, o[k]))
                    for q in range(mt.searchsorted(t[k]), mt.searchsorted(t[k] + pd.Timedelta(minutes=tf))):
                        if (mh1[q] + ms1[q] >= lvl) if d == 1 else (ml1[q] <= lvl):
                            te = mt[q]; e = max(lvl, mo1[q] + ms1[q]) if d == 1 else min(lvl, mo1[q]); break
                    stp = f - 1.0 if d == 1 else f + 1.0
                    if abs(e - stp) > cap: stp = e - d * cap
                    out.append(dict(t=te, d=d, e=e, stop=stp, E=lvl, F=f)); break
                f = min(f, l[k]) if d == 1 else max(f, h[k])
    return pd.DataFrame(out)

def entries_choch(m1, S, E, tf=5, piv=2, lo=32, hi=68, min_hh=2, cap=20.0, max_h=8):
    """Owner 4 Dec (charts 6 Nov A/B): after an RSI extreme (<= lo for buys) price makes SMALL higher highs on M5
    (pivots `piv` bars each side, >= min_hh rising highs since the low L), then a change of character = an M5 close
    above the highest small high since L -> BUY at the next bar open. Stop $1 under L (cap `cap`). Sell = mirror."""
    import research.owner_af_more as M
    b = O.bars(m1, tf); t = b.index; o, h, l, c = b.o.to_numpy(), b.h.to_numpy(), b.l.to_numpy(), b.c.to_numpy()
    r = M.W.rsi(c); sp = m1.sp.reindex(t).fillna(0).to_numpy(); S, E = pd.Timestamp(S), pd.Timestamp(E); out = []
    for d in (1, -1):
        X, Y = (l, h) if d == 1 else (h, l)          # X = side of the extreme L, Y = side of the small highs
        st = None                                    # dict(L, Li, t0)
        for i in range(20, len(b) - 1):
            if (d == 1 and r[i] <= lo) or (d == -1 and r[i] >= hi):
                if st is None or d * (st['L'] - X[i]) > 0 or i - st['Li'] > 0 and st.get('done'):
                    st = dict(L=X[i], Li=i, done=False)
            if st is None or st['done']: continue
            if d * (st['L'] - X[i]) > 0: st.update(L=X[i], Li=i)                       # new extreme: restart
            if t[i] - t[st['Li']] > pd.Timedelta(hours=max_h): st = None; continue
            # small pivots fully confirmed by bar i, formed after L
            hs = [Y[k] for k in range(st['Li'] + 1, i - piv + 1)
                  if Y[k] == (Y[k - piv:k + piv + 1].max() if d == 1 else Y[k - piv:k + piv + 1].min())]
            if len(hs) < 1: continue
            rise = 1 + sum(1 for a, z in zip(hs, hs[1:]) if d * (z - a) > 0)
            top = max(hs) if d == 1 else min(hs)
            if rise >= min_hh and d * (c[i] - top) > 0:
                tt = t[i + 1]
                if S <= tt < E:
                    e = o[i + 1] + (sp[i + 1] if d == 1 else 0); stp = st['L'] - d * 1.0
                    if abs(e - stp) > cap: stp = e - d * cap
                    if d * (e - stp) > 0.5: out.append(dict(t=tt, d=d, e=e, stop=stp, L=st['L'], top=top))
                st['done'] = True
    return pd.DataFrame(out).sort_values('t').reset_index(drop=True) if out else pd.DataFrame(out)
