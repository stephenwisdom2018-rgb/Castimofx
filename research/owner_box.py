"""Owner drawing 5 Dec 2026 (box structure): A low, B high, C higher low, D higher high (breaks B),
E = pull back into the box [C..B] (old high B = support) -> BUY, stop under C, F = target. Sell = mirror.
Structure from M5 price pivots (piv bars each side, zigzag), known piv bars after D. Entries tried (M1 precision):
 touchB  : limit at B          mid : limit at the middle of the box
 green5  : after B touched, first M5 candle closing up (close > open) -> next bar open
 rsi1    : after B touched, M1 RSI went <= 32 and crosses back above 50 -> next bar
 breakD  : after the pull back into the box (E), buy stop at D (owner 5 Dec, target $10)
 choch1  : after B touched, M1 close above the last M1 small high (2-bar pivot) made after the touch -> next bar
Cancel if price trades below C before entry, or after max_h hours."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_levels as O, research.owner_af_ideas as I, research.owner_af_run as R, research.owner_af_more as M

def zigzag(b, piv):
    H, L = b.h.to_numpy(), b.l.to_numpy(); pts = []
    for i in range(piv, len(b) - piv):
        if H[i] == H[i - piv:i + piv + 1].max(): pts.append((i, 'H', H[i]))
        if L[i] == L[i - piv:i + piv + 1].min(): pts.append((i, 'L', L[i]))
    z = []
    for p in pts:
        if z and z[-1][1] == p[1]:
            if (p[1] == 'H' and p[2] >= z[-1][2]) or (p[1] == 'L' and p[2] <= z[-1][2]): z[-1] = p
        else: z.append(p)
    return z

def entries(m1, S, E, how='touchB', piv=3, cap=25.0, max_h=8, stop_at='C'):
    b = O.bars(m1, 5); t5 = b.index; z = zigzag(b, piv)
    mt = m1.index; mo, mh, ml, mc, ms = (m1[k].to_numpy() for k in ('o', 'h', 'l', 'c', 'sp'))
    r1 = M.W.rsi(mc); S, E = pd.Timestamp(S), pd.Timestamp(E); out = []
    for k in range(3, len(z)):
        a, bb, c, dd = z[k - 3], z[k - 2], z[k - 1], z[k]
        d = 1 if a[1] == 'L' else -1
        if d * (c[2] - a[2]) <= 0 or d * (dd[2] - bb[2]) <= 0: continue          # higher low, higher high
        B, C = bb[2], c[2]; mid = (B + C) / 2
        t0 = t5[dd[0] + piv] + pd.Timedelta(minutes=5)                         # D known after piv more M5 bars
        if not (S <= t0 < E): continue
        j0, j1 = mt.searchsorted(t0), mt.searchsorted(t0 + pd.Timedelta(hours=max_h))
        touched = False; low = None; rsi_dip = False; sh = None; e = te = None
        for j in range(j0, min(j1, len(mt) - 1)):
            ask_lo, bid_hi = ml[j] + ms[j], mh[j]
            if d * ((ml[j] if d == 1 else mh[j] + ms[j]) - C) <= 0: break         # through C: shape failed
            if not touched and ((d == 1 and ask_lo <= B) or (d == -1 and bid_hi >= B)):
                touched = True; low = ml[j] if d == 1 else mh[j]
                if how == 'touchB': e, te = (min(B, mo[j] + ms[j]) if d == 1 else max(B, mo[j])), mt[j]; break
            if how == 'mid' and ((d == 1 and ask_lo <= mid) or (d == -1 and bid_hi >= mid)):
                e, te = (min(mid, mo[j] + ms[j]) if d == 1 else max(mid, mo[j])), mt[j]; break
            if not touched: continue
            if how == 'breakD' and ((d == 1 and mh[j] + ms[j] >= dd[2]) or (d == -1 and ml[j] <= dd[2])):
                if (d == 1 and low <= ml[j]) or (d == -1 and low >= mh[j]) or True:
                    e, te = (max(dd[2], mo[j] + ms[j]) if d == 1 else min(dd[2], mo[j])), mt[j]
                    if j > j0: break
                    e = None; break
            low = min(low, ml[j]) if d == 1 else max(low, mh[j])
            nxt = j + 1; go = False
            if how == 'green5' and (mt[nxt].minute % 5 == 0):                   # an M5 candle just closed
                j5 = mt.searchsorted(mt[nxt] - pd.Timedelta(minutes=5))
                go = d * (mc[j] - mo[j5]) > 0
            if how == 'rsi1':
                if (d == 1 and r1[j] <= 32) or (d == -1 and r1[j] >= 68): rsi_dip = True
                go = rsi_dip and ((d == 1 and r1[j] > 50) or (d == -1 and r1[j] < 50))
            if how == 'choch1':
                if j - 2 >= j0 and (mh[j - 2] == mh[j - 4:j + 1].max() if d == 1 else ml[j - 2] == ml[j - 4:j + 1].min()):
                    sh = mh[j - 2] if d == 1 else ml[j - 2]
                go = sh is not None and d * (mc[j] - sh) > 0
            if go: e, te = mo[nxt] + (ms[nxt] if d == 1 else 0), mt[nxt]; break
        if e is None: continue
        ref = C if stop_at == 'C' or low is None else low
        stp = ref - d * 1.0
        if d * (e - stp) <= 0.5: continue
        if abs(e - stp) > cap: stp = e - d * cap
        out.append(dict(t=te, d=d, e=e, stop=stp, B=B, C=C, D=dd[2]))
    return pd.DataFrame(out)

if __name__ == '__main__':
    m = I.load('data/XAUUSDb_M1_2025-12_2026-11.csv')
    S, E = os.environ.get('S', '2026-10-01'), os.environ.get('E', '2026-11-01')
    for how in ('touchB', 'mid', 'green5', 'rsi1', 'choch1'):
        for sa in ('C', 'E'):
            if how in ('touchB', 'mid') and sa == 'E': continue
            st = entries(m, S, E, how=how, stop_at=sa)
            for nm, kw in (('t15', dict(trail=15, arm=15)), ('t40', dict(trail=40, arm=40))):
                r = R.sim(m, st, sl=30, tp=999, **kw)
                w, l = r[r.pnl > 0], r[r.pnl <= 0]
                print(f"{how:7s} stop {sa} {nm} setups {len(st):3d}", R.stats(r), len(w), round(w.pnl.sum()), len(l), round(l.pnl.sum()), flush=True)

def entries_rbr(m1, S, E, piv=3, strong=2.0, how='top', cap=25.0, max_h=24, zones=False):
    """Rally-Base-Rally (owner 5 Dec): A low -> B high -> C base (higher low) -> D high, rally C->D >= strong x (B-C)
    and D above B. Zone = C low .. high of the C base candle (M5). BUY on the first return into the zone
    (how: 'top' = limit at zone top, 'mid' = middle, 'rsi' = in zone + M1 RSI<=32 then > 50). Stop $1 under C. Sell mirror."""
    b = O.bars(m1, 5); t5 = b.index; z = zigzag(b, piv); H5, L5 = b.h.to_numpy(), b.l.to_numpy()
    mt = m1.index; mo, mh, ml, mc, ms = (m1[k].to_numpy() for k in ('o', 'h', 'l', 'c', 'sp'))
    r1 = M.W.rsi(mc); S, E = pd.Timestamp(S), pd.Timestamp(E); out = []
    for k in range(3, len(z)):
        a, bb, c, dd = z[k - 3], z[k - 2], z[k - 1], z[k]
        d = 1 if a[1] == 'L' else -1
        if d * (c[2] - a[2]) <= 0 or d * (dd[2] - bb[2]) <= 0: continue
        if abs(dd[2] - c[2]) < strong * abs(bb[2] - c[2]): continue
        C = c[2]; top = H5[c[0]] if d == 1 else L5[c[0]]
        if abs(top - C) < 0.5: top = C + d * 0.5
        lvl = top if how == 'top' else (top + C) / 2
        t0 = t5[dd[0] + piv] + pd.Timedelta(minutes=5)
        if not (S <= t0 < E): continue
        if zones: out.append(dict(t0=t0, d=d, lvl=lvl, C=C, top=top)); continue
        j0, j1 = mt.searchsorted(t0), mt.searchsorted(t0 + pd.Timedelta(hours=max_h))
        e = te = None; inz = False; dip = False
        for j in range(j0, min(j1, len(mt) - 1)):
            if d * ((ml[j] if d == 1 else mh[j] + ms[j]) - C) <= 0: break
            hit = (ml[j] + ms[j] <= lvl) if d == 1 else (mh[j] >= lvl)
            if how in ('top', 'mid') and hit:
                e, te = (min(lvl, mo[j] + ms[j]) if d == 1 else max(lvl, mo[j])), mt[j]; break
            if how == 'rsi':
                if (ml[j] + ms[j] <= top) if d == 1 else (mh[j] >= top): inz = True
                if inz and ((d == 1 and r1[j] <= 32) or (d == -1 and r1[j] >= 68)): dip = True
                if dip and ((d == 1 and r1[j] > 50) or (d == -1 and r1[j] < 50)):
                    e, te = mo[j + 1] + (ms[j + 1] if d == 1 else 0), mt[j + 1]; break
        if e is None: continue
        stp = C - d * 1.0
        if d * (e - stp) <= 0.5: continue
        if abs(e - stp) > cap: stp = e - d * cap
        out.append(dict(t=te, d=d, e=e, stop=stp, C=C, top=top, D=dd[2]))
    return pd.DataFrame(out)

def rbr_retry(m1, S, E, piv=3, how='mid', sl=5.0, tp=30.0, tries=5, max_h=24, **kw):
    """Owner 5 Dec: always an entry - if a zone trade stops out, wait for price to come back to the zone level and
    enter again, until it wins (max `tries`, within `max_h` h). Small fixed stop, bigger target. One trade at a time."""
    zs = entries_rbr(m1, S, E, piv=piv, how=how, max_h=max_h, zones=True, **kw)
    if not len(zs): return pd.DataFrame()
    mt = m1.index; mh, ml, ms, mo = m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.o.to_numpy()
    busy = pd.Timestamp(0); rows = []
    for zr in zs.sort_values('t0').itertuples():
        d, lvl = zr.d, zr.lvl; tstart = max(zr.t0, busy); tend = zr.t0 + pd.Timedelta(hours=max_h)
        n = 0; armed = tstart == zr.t0      # after a stop: price must leave the level first, then come back
        j = mt.searchsorted(tstart); j1 = mt.searchsorted(tend)
        while n < tries and j < min(j1, len(mt) - 1):
            ask_lo, ask_hi = ml[j] + ms[j], mh[j] + ms[j]
            touch = (ask_lo <= lvl <= ask_hi) if d == 1 else (ml[j] <= lvl <= mh[j])
            if not touch: armed = True; j += 1; continue
            if not armed: j += 1; continue
            e = lvl; st = pd.DataFrame([dict(t=mt[j], d=d, e=e, stop=e - d * sl)])
            r = R.sim(m1, st, sl=sl, tp=tp)
            if not len(r): break
            r['try'] = n + 1; rows.append(r.iloc[0].to_dict()); n += 1
            busy = r.out.iloc[0]; j = mt.searchsorted(busy) + 1; armed = False
            if r.pnl.iloc[0] > 0: break
    return pd.DataFrame(rows)
