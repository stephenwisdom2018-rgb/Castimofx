"""Owner idea (30 Nov 2026), ZONE VALIDITY ONLY (no stop/target yet). M5, BUY side (SELL mirrors):
1) RSI14 <= 30; 2) then 3 green candles at the MA10 (1st touches the MA, 2nd/3rd through or above it), within `win` bars;
3) price rises at least `run` $ above the 3rd candle close; 4) price comes back and SWEEPS a price (key 'low' = the lowest
low from the RSI<=30 bar to the signal, key 'entry' = the 3rd candle close); 5) BUY at the close of the next green candle.
Check: from that entry, does +X come before -X (M1)? Baseline = every green (red) M5 candle close in the same period."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.wonder as W, research.owner_levels as O

def setups(m1, S, E, lo=30, hi=70, win=24, run=20.0, wait_days=5, key='low', ma='first', finish=None):
    """ma='first': the 1st candle touches the MA; ma='any': the MA is inside the 3 candles (owner 30 Nov, 22 Oct example).
    key='start' = the open of the 1st candle is the swept point and the run is measured from it.
    finish=70: before the return, the RSI must first finish its swing (>= 70 for a buy setup, <= 30 for a sell; owner
    30 Nov); with finish set, run=0 means no $ run is needed."""
    b = O.bars(m1, 5); r = W.rsi(b.c.to_numpy())
    o, h, l, c, m = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c', 'ma')); ix = b.index; n = len(b)
    out = []; i = 20; S, E = pd.Timestamp(S), pd.Timestamp(E); wb = wait_days * 288
    while i < n - 3:
        d = 1 if r[i] <= lo else (-1 if r[i] >= hi else 0)
        if d == 0 or not (S <= ix[i] < E): i += 1; continue
        found = None
        for a in range(i, min(i + win, n - 3)):
            if np.isnan(m[a]): continue
            if not all((c[j] - o[j]) * d > 0 for j in range(a, a + 3)): continue
            if ma == 'first':
                if not (l[a] <= m[a] <= h[a]): continue
                if not all((l[j] <= m[j] <= h[j]) or ((l[j] > m[j]) if d == 1 else (h[j] < m[j])) for j in (a + 1, a + 2)): continue
            elif not any(l[j] <= m[j] <= h[j] for j in range(a, a + 3)): continue
            found = a; break
        if found is None: i += 1; continue
        a = found; s3 = a + 2; P = c[s3]
        ext = l[i:s3 + 1].min() if d == 1 else h[i:s3 + 1].max()
        X = ext if key == 'low' else (o[a] if key == 'start' else P)
        if key == 'start': P = o[a]
        k = s3 + 1; ran = False; ent = None; got_run = got_rsi = False
        while k < min(s3 + wb, n):
            if not ran:
                ok_run = ((h[k] - P) >= run) if d == 1 else ((P - l[k]) >= run)
                ok_rsi = finish is None or (r[k] >= finish if d == 1 else r[k] <= 100 - finish)
                got_run |= ok_run; got_rsi |= ok_rsi
                if got_run and got_rsi: ran = True
                if (d == 1 and l[k] < ext) or (d == -1 and h[k] > ext): break      # broke the swing before the run
            else:
                if (d == 1 and l[k] < X) or (d == -1 and h[k] > X):               # sweep
                    for q in range(k, min(k + 12, n)):                            # next candle of our colour
                        if (c[q] - o[q]) * d > 0: ent = q; break
                    break
            k += 1
        if ent is not None:
            out.append(dict(rsi_t=ix[i], sig_t=ix[s3], sweep=X, entry_t=ix[ent] + pd.Timedelta(minutes=5), entry=c[ent], d=d))
        i = (ent if ent is not None else k) + 1
    return out

def first_hit(m1, t, e, d, X):
    mh, ml, mt = m1.h.to_numpy(), m1.l.to_numpy(), m1.index
    j = mt.searchsorted(t); up = (mh[j:] - e) if d == 1 else (e - ml[j:]); dn = (e - ml[j:]) if d == 1 else (mh[j:] - e)
    a = np.argmax(up >= X) if (up >= X).any() else 10**9; b = np.argmax(dn >= X) if (dn >= X).any() else 10**9
    return None if a == b == 10**9 else a < b
