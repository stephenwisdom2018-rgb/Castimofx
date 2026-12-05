"""Owner (3 Dec 2026), BUY (SELL = mirror), M1, RSI14:
A low, B high, C low (vs A: any), D = price passes B, E high above B, F low ABOVE C, G = price passes E.
Coming down from G, the FIRST low it breaks = line L (F or any newer low between F and G; M1 pivot lows, 3 bars each side,
used only once known). On the way down RSI must reach <= 30 (bottom H). Then BUY when price comes back up to line L
with RSI >= rsi_buy (68/70): entry at the next M1 open after the closed bar that is back at L with that RSI.
Stop $1 under H, max `cap` $. A-F swings from RSI 35/65 (used only once confirmed). Window: `max_h` hours after G."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_levels as O, research.owner_af_ideas as I, research.owner_af_run as R, research.owner_af_more as M
from research.owner_abcd import swings_conf

def entries(m1, S, E, lo=35, hi=65, rsi_dn=30, rsi_buy=68, cap=20.0, max_h=24, k=3, skip=((12, 15),), near=None):
    """near=X: only the FIRST bar back at line L counts, and it must close within X $ of L (buy AT the line), else no trade."""
    b = O.bars(m1, 1); sw = swings_conf(b, lo, hi); t = b.index; n = len(t)
    o, h, l, c = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c')); r = M.W.rsi(c)
    sp = m1.sp.reindex(t).fillna(0).to_numpy(); S, E = pd.Timestamp(S), pd.Timestamp(E); out = []
    for q in range(4, len(sw)):
        A_, B_, C_, E_, F_ = sw[q - 4], sw[q - 3], sw[q - 2], sw[q - 1], sw[q]
        d = 1 if A_[0] == 'low' else -1
        if d == 1 and not (E_[1] > B_[1] and F_[1] > C_[1]): continue
        if d == -1 and not (E_[1] < B_[1] and F_[1] < C_[1]): continue
        i0 = F_[3] + 1                                              # F is known here
        end = min(n, t.searchsorted(t[i0] + pd.Timedelta(hours=48)))
        g = next((i for i in range(i0, end) if (h[i] > E_[1] if d == 1 else l[i] < E_[1])), None)   # G: passes E
        if g is None: continue
        end = min(n, t.searchsorted(t[g] + pd.Timedelta(hours=max_h)))
        piv = [(F_[1], F_[2])]                                     # lows known so far (F first)
        L = None; H = None; down = False; tL = tH = None
        for i in range(g + 1, end):
            p = i - k                                              # pivot known at i
            if p > F_[2] + k:
                win = l[p - k:p + k + 1] if d == 1 else h[p - k:p + k + 1]
                if (d == 1 and l[p] == win.min()) or (d == -1 and h[p] == win.max()):
                    piv.append((l[p] if d == 1 else h[p], p))
            if L is None:
                lvl = max(x[0] for x in piv) if d == 1 else min(x[0] for x in piv)   # first low it meets coming down
                if (d == 1 and l[i] < lvl) or (d == -1 and h[i] > lvl): L = lvl; H = l[i] if d == 1 else h[i]; tH = t[i]; tL = t[next(x[1] for x in piv if x[0] == lvl)]
                continue
            if (d == 1 and l[i] < H) or (d == -1 and h[i] > H): H, tH = (l[i] if d == 1 else h[i]), t[i]
            if (d == 1 and r[i] <= rsi_dn) or (d == -1 and r[i] >= 100 - rsi_dn): down = True
            back = (c[i] >= L) if d == 1 else (c[i] <= L)
            if down and back:
                if near is not None and (abs(c[i] - L) > near or not ((d == 1 and r[i] >= rsi_buy) or (d == -1 and r[i] <= 100 - rsi_buy))): break
                if ((d == 1 and r[i] >= rsi_buy) or (d == -1 and r[i] <= 100 - rsi_buy)) and i + 1 < n:
                    tt = t[i + 1]
                    if S <= tt < E and not any(a <= tt.hour <= z for a, z in skip):
                        e = o[i + 1] + (sp[i + 1] if d == 1 else 0); stp = H - d * 1.0
                        if abs(e - stp) > cap: stp = e - d * cap
                        if (e - stp) * d > 0: out.append(dict(t=tt, d=d, e=e, stop=stp, line=L, H=H, rsi=round(r[i]), tE=t[E_[2]], tF=t[F_[2]], tG=t[g], tL=tL, tH=tH))
                    break
                if not down: continue
    return pd.DataFrame(out)

if __name__ == '__main__':
    m = I.load('data/XAUUSDb_M1_2025-12_2026-11.csv')
    for rb in (68, 70):
        st = entries(m, '2026-11-01', '2026-11-26', rsi_buy=rb)
        for nm, kw in (('trail 15', dict(sl=30, trail=15, arm=15)), ('tp 10', dict(sl=30, tp=10)), ('tp 15', dict(sl=30, tp=15))):
            print('Nov RSI', rb, nm, R.stats(R.sim(m, st, **kw)), flush=True)


def entries2(m1, S, E, lo=35, hi=65, rsi_dn=30, rsi_buy=70, cap=20.0, max_h=24, k=3, skip=((12, 15),)):
    """Owner's drawing (3 Dec 2026), BUY (SELL = mirror): A low, B high, C low, D high above B, E low, F high above D.
    Coming down from F price SWEEPS lows (any M1 pivot low, 3 bars each side, formed between A and F) and RSI reaches
    <= 30 (bottom G). When price comes back up to the swept line (the last low it swept = the first it meets going up),
    wait: BUY at the next M1 open as soon as RSI >= rsi_buy (inside or above the line). Stop $1 under G, max `cap` $.
    The entry is always after F is confirmed (no look-ahead)."""
    b = O.bars(m1, 1); sw = swings_conf(b, lo, hi); t = b.index; n = len(t)
    o, h, l, c = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c')); r = M.W.rsi(c)
    sp = m1.sp.reindex(t).fillna(0).to_numpy(); S, E = pd.Timestamp(S), pd.Timestamp(E); out = []
    for q in range(5, len(sw)):
        A_, B_, C_, D_, E_, F_ = sw[q - 5:q + 1]
        d = 1 if A_[0] == 'low' else -1
        if d == 1 and not (D_[1] > B_[1] and F_[1] > D_[1]): continue
        if d == -1 and not (D_[1] < B_[1] and F_[1] < D_[1]): continue
        piv = []
        for p in range(A_[2] + k, F_[2] - k + 1):                  # lows (highs for a sell) formed between A and F
            w = l[p - k:p + k + 1] if d == 1 else h[p - k:p + k + 1]
            if (d == 1 and l[p] == w.min()) or (d == -1 and h[p] == w.max()): piv.append(l[p] if d == 1 else h[p])
        if not piv: continue
        end = min(n, t.searchsorted(t[F_[2]] + pd.Timedelta(hours=max_h)))
        swept = None; G = None; down = False; armed = False
        for i in range(F_[2] + 1, end):
            if d == 1:
                hit = [x for x in piv if l[i] < x and (swept is None or x < swept)]
                if hit and not armed: swept = min(hit) if swept is None else min(min(hit), swept)
            else:
                hit = [x for x in piv if h[i] > x and (swept is None or x > swept)]
                if hit and not armed: swept = max(hit) if swept is None else max(max(hit), swept)
            G = (l[i] if G is None else min(G, l[i])) if d == 1 else (h[i] if G is None else max(G, h[i]))
            if swept is None: continue
            if (d == 1 and r[i] <= rsi_dn) or (d == -1 and r[i] >= 100 - rsi_dn): down = True
            if down and not armed and ((d == 1 and h[i] >= swept) or (d == -1 and l[i] <= swept)): armed = True   # back at the line
            if armed and ((d == 1 and r[i] >= rsi_buy) or (d == -1 and r[i] <= 100 - rsi_buy)) and i + 1 < n and i >= F_[3]:
                tt = t[i + 1]
                if S <= tt < E and not any(a <= tt.hour <= z for a, z in skip):
                    e = o[i + 1] + (sp[i + 1] if d == 1 else 0); stp = G - d * 1.0
                    if abs(e - stp) > cap: stp = e - d * cap
                    if (e - stp) * d > 0: out.append(dict(t=tt, d=d, e=e, stop=stp, line=swept, G=G, rsi=round(r[i])))
                break
    return pd.DataFrame(out).drop_duplicates('t') if out else pd.DataFrame(out)


def filtered(m1, st, depth=3.0, h4_gap=40.0, cap=15.0):
    """3 Dec 2026 improvement of entries2: sweep at least `depth` $ under the line (to G), price at least `h4_gap` $
    from the H4 EMA50 in the trade direction, stop capped at `cap` $. Exit: target $40 (sim(sl=30, tp=40))."""
    h4 = m1.c.resample('240min').last().dropna(); e50 = h4.ewm(span=50, adjust=False).mean()
    x = st.copy(); x['depth'] = (x.line - x.G).abs(); x['h4d'] = x.d * ((h4 - e50).shift(1).reindex(x.t, method='ffill').to_numpy())
    x = x[(x.depth >= depth) & (x.h4d > h4_gap)].copy()
    x['stop'] = [s if abs(e - s) <= cap else e - d * cap for e, s, d in zip(x.e, x.stop, x.d)]
    return x


def entries3(m1, S, E, lo=45, hi=55, rsi_dn=30, rsi_buy=70, stop=10.0, look_h=4, max_h=24, k=3, skip=((12, 15),)):
    """Owner (3 Dec 2026) SHORT pattern, BUY (SELL = mirror): any swing high F (RSI swings lo/hi); coming down from F price
    sweeps a low (M1 pivot low, 3 bars each side, formed in the `look_h` hours before F) and RSI reaches <= 30 (G);
    price comes back to the swept low's price -> BUY as soon as RSI >= 70 (next M1 open). Fixed stop `stop` $.
    After a stop the next pattern is simply the next one found (each F is its own pattern)."""
    b = O.bars(m1, 1); sw = swings_conf(b, lo, hi); t = b.index; n = len(t)
    o, h, l, c = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c')); r = M.W.rsi(c)
    sp = m1.sp.reindex(t).fillna(0).to_numpy(); S, E = pd.Timestamp(S), pd.Timestamp(E); out = []
    for F_ in sw:
        d = 1 if F_[0] == 'high' else -1                            # top F -> buy setup; bottom F -> sell setup
        f = F_[2]; p0 = max(k, t.searchsorted(t[f] - pd.Timedelta(hours=look_h)))
        piv = []
        for p in range(p0, f - k + 1):
            w = l[p - k:p + k + 1] if d == 1 else h[p - k:p + k + 1]
            if (d == 1 and l[p] == w.min()) or (d == -1 and h[p] == w.max()): piv.append(l[p] if d == 1 else h[p])
        if not piv: continue
        end = min(n, t.searchsorted(t[f] + pd.Timedelta(hours=max_h))); swept = None; down = armed = False
        for i in range(f + 1, end):
            if not armed:
                hit = [x for x in piv if (l[i] < x if d == 1 else h[i] > x)]
                if hit: swept = (min(hit) if d == 1 else max(hit)) if swept is None else (min(min(hit), swept) if d == 1 else max(max(hit), swept))
            if swept is None: continue
            if (d == 1 and r[i] <= rsi_dn) or (d == -1 and r[i] >= 100 - rsi_dn): down = True
            if down and not armed and ((d == 1 and h[i] >= swept) or (d == -1 and l[i] <= swept)): armed = True
            if armed and ((d == 1 and r[i] >= rsi_buy) or (d == -1 and r[i] <= 100 - rsi_buy)) and i + 1 < n and i >= F_[3]:
                tt = t[i + 1]
                if S <= tt < E and not any(a <= tt.hour <= z for a, z in skip):
                    e = o[i + 1] + (sp[i + 1] if d == 1 else 0)
                    out.append(dict(t=tt, d=d, e=e, stop=e - d * stop, line=swept, past=(e - swept) * d))
                break
    return pd.DataFrame(out).drop_duplicates('t') if out else pd.DataFrame(out)


def chains(m1, S, E, max_tries=5, stop=10.0, rsi_buy=70, rsi_dn=30, max_h=24, ex=None, trend=None, **kw):
    """trend: None, 'h4' (H4 EMA50 side), 'm15' (M15 EMA200 side) or 'both': first entries only WITH that trend."""
    """Owner (3 Dec 2026) re-entries on the short pattern. After a STOP:
      - if RSI did NOT drop back to <= 30 (from the entry up to the stop): buy again as soon as price is back at the line
        (buy stop at the line);
      - if RSI DID drop to <= 30: the pattern repeats -> wait for price back at the line, then buy at RSI >= 70.
    A winning (non-stop) exit ends the pattern. Up to `max_tries` trades per pattern, within `max_h` hours of the first.
    Trades never overlap (one at a time across all patterns). Returns the trade list (t, out, pnl, worst, d, try)."""
    ex = ex or dict(sl=30, trail=15, arm=15)
    st = entries3(m1, S, E, stop=stop, rsi_buy=rsi_buy, rsi_dn=rsi_dn, **kw)
    if trend and len(st):
        import research.owner_small_fvg as V
        ok = pd.Series(True, index=st.index)
        if trend in ('h4', 'both'): ok &= st.d == V.trend(m1, st.t, 240, 50)
        if trend in ('m15', 'both'): ok &= st.d == V.trend(m1, st.t, 15, 200)
        st = st[ok]
    b = O.bars(m1, 1); t = b.index; n = len(t); h, l, c, o = b.h.to_numpy(), b.l.to_numpy(), b.c.to_numpy(), b.o.to_numpy()
    r = M.W.rsi(c); sp = m1.sp.reindex(t).fillna(0).to_numpy(); busy = pd.Timestamp(0); rows = []
    for s in st.sort_values('t').itertuples():
        if s.t <= busy: continue
        d, line = s.d, s.line; first = s.t; e = s.e; tt = s.t
        for k_ in range(max_tries):
            x = R.sim(m1, pd.DataFrame([dict(t=tt, d=d, e=e, stop=e - d * stop)]), **ex)
            if not len(x): break
            x = x.iloc[0]; rows.append(dict(t=tt, out=x.out, pnl=x.pnl, worst=x.worst, d=d, tr=k_ + 1, line=line, e=e)); busy = x.out
            stopped = x.pnl <= -stop + 0.5
            if not stopped: break
            i0, i1 = t.searchsorted(tt), t.searchsorted(x.out)
            dropped = bool(((r[i0:i1 + 1] <= rsi_dn) if d == 1 else (r[i0:i1 + 1] >= 100 - rsi_dn)).any())
            end = min(n, t.searchsorted(first + pd.Timedelta(hours=max_h))); nxt = None; dn = dropped; back = False
            for i in range(i1 + 1, end):
                if not dn and ((d == 1 and r[i] <= rsi_dn) or (d == -1 and r[i] >= 100 - rsi_dn)): dn = True
                at = (h[i] + sp[i] >= line) if d == 1 else (l[i] <= line)
                if not dropped and not dn and at:                   # no RSI 30 again: buy back at the line
                    nxt = (t[i], max(line, o[i] + sp[i]) if d == 1 else min(line, o[i])); break
                if dn:                                              # pattern repeats: back at the line, then RSI 70
                    if at: back = True
                    if back and ((d == 1 and r[i] >= rsi_buy) or (d == -1 and r[i] <= 100 - rsi_buy)) and i + 1 < n:
                        nxt = (t[i + 1], o[i + 1] + (sp[i + 1] if d == 1 else 0)); break
            if nxt is None or not (pd.Timestamp(S) <= nxt[0] < pd.Timestamp(E)): break
            tt, e = nxt
    return pd.DataFrame(rows)
