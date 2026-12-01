"""Owner (1 Dec 2026): find MORE winning A-F setups. Same rules as owner_abcdef (buy at the B line when RSI was already met,
else after F), with the filters found in owner_af_why (skip 12:00-15:59 and 20:00-23:59, C at least $5 beyond A).
Variants: chart timeframe (1/2/3/5 min), RSI swing levels, waiting time. Outcome: +$20 before -$20."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import numpy as np, pandas as pd
import research.apostle as A, research.owner_levels as O, research.owner_abcdef as F, research.wonder as W

def swings(b, lo, hi):
    r = W.rsi(b.c.to_numpy()); H, L = b.h.to_numpy(), b.l.to_numpy(); t = b.index; out = []; st = 0; ext = et = None
    for i in range(20, len(r)):
        if st == 0:
            if r[i] <= lo: st, ext, et = -1, L[i], t[i]
            elif r[i] >= hi: st, ext, et = 1, H[i], t[i]
            continue
        if st == -1:
            if L[i] < ext: ext, et = L[i], t[i]
            if r[i] >= hi: out.append(('low', ext, et)); st, ext, et = 1, H[i], t[i]
        else:
            if H[i] > ext: ext, et = H[i], t[i]
            if r[i] <= lo: out.append(('high', ext, et)); st, ext, et = -1, L[i], t[i]
    return out, r

def setups(m1, S, E, tf=1, lo=32, hi=68, flo=30, max_h=24, ac_min=5.0, reentry=0, away=5.0, skip=((12, 15), (20, 23)), shift=0.0):
    """reentry=n: after an entry, up to n more entries at the same line, each after price went `away` $ our way first.
    skip: server hours (from, to incl.) with no entries."""
    b = O.bars(m1, tf); sw, r = swings(b, lo, hi)
    o, h, l, c = b.o.to_numpy(), b.h.to_numpy(), b.l.to_numpy(), b.c.to_numpy(); sp = m1.sp.reindex(b.index).fillna(0).to_numpy(); t = b.index
    out = []; S, E = pd.Timestamp(S), pd.Timestamp(E); nb = max_h * 60 // tf
    for k in range(3, len(sw)):
        A_, B_, C_, E_ = sw[k - 3], sw[k - 2], sw[k - 1], sw[k]
        d = 1 if E_[0] == 'high' else -1
        ok = (A_[0] == 'low' and C_[1] < A_[1] - ac_min and E_[1] > B_[1]) if d == 1 else \
             (A_[0] == 'high' and C_[1] > A_[1] + ac_min and E_[1] < B_[1])
        if not ok or not (S <= E_[2] < E): continue
        line, cc = B_[1] + shift, C_[1]; j = t.searchsorted(E_[2]) + 1; j_end = t.searchsorted(E_[2] + pd.Timedelta(hours=max_h));   # real 24 h (weekends count)
        under = rsi_ok = False
        left = [reentry]
        def _again(j, line=line, d=d, j_end=j_end):            # wait until price is `away` $ our way, then re-arm
            if left[0] <= 0: return j_end
            left[0] -= 1; k = j + 1
            while k < j_end and not ((d == 1 and h[k] >= line + away) or (d == -1 and l[k] <= line - away)): k += 1
            return k + 1
        while j < j_end:
            # entries are checked BEFORE the cancel (a fill inside a bar that later breaks C is a real trade).
            # 'at line' = limit at the line while price is above it; 'after F' = buy stop at the line after a bar CLOSED
            # under it (F). Fills at the open when the bar gaps through the line.
            if not under and rsi_ok and ((d == 1 and l[j] + sp[j] <= line) or (d == -1 and h[j] >= line)):
                px = min(line, o[j] + sp[j]) if d == 1 else max(line, o[j])
                out.append((t[j], d, line, 'at line', px, A_, B_, C_, E_)); j = _again(j); under = False; continue
            if under and rsi_ok and ((d == 1 and h[j] + sp[j] >= line) or (d == -1 and l[j] <= line)) \
                    and not ((d == 1 and r[j - 1] <= flo) or (d == -1 and r[j - 1] >= 100 - flo)):
                px = max(line, o[j] + sp[j]) if d == 1 else min(line, o[j])
                out.append((t[j], d, line, 'after F', px, A_, B_, C_, E_)); j = _again(j); under = False; continue
            if (d == 1 and l[j] < cc) or (d == -1 and h[j] > cc): break
            if (d == 1 and c[j] < line) or (d == -1 and c[j] > line): under = True       # closed under the line = F
            if (d == 1 and r[j] <= flo) or (d == -1 and r[j] >= 100 - flo): rsi_ok = True
            j += 1
    df = pd.DataFrame(out, columns=['t', 'd', 'line', 'how', 'e', 'A', 'B', 'C', 'E'])
    if len(df):
        bad = np.zeros(len(df), bool)
        for a, z in skip: bad |= df.t.dt.hour.between(a, z).to_numpy()
        df = df[~bad]
    return df

def score(m1, df):
    w = [F.first_hit(m1, r.t, r.e, r.d, 20) for r in df.itertuples()]; w = [x for x in w if x is not None]
    return len(w), round(100 * np.mean(w)) if w else None

if __name__ == '__main__':
    m1 = A.load()
    for kw in (dict(), dict(tf=2), dict(tf=3), dict(tf=5), dict(lo=35, hi=65), dict(lo=30, hi=70), dict(flo=35),
               dict(max_h=48), dict(ac_min=3.0), dict(tf=3, lo=35, hi=65)):
        df = setups(m1, '2026-01-05', '2026-11-26', **kw)
        a = score(m1, df[df.t < '2026-07-01']); b = score(m1, df[df.t >= '2026-07-01'])
        print(kw or 'base M1', 'Jan-Jun', a, 'Jul-Nov', b)
