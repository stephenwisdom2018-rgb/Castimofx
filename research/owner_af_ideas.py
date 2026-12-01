"""Owner (1 Dec 2026): price-action ideas on the A-F setup, worked on the worst month (May 2026).
1) CHOCH: after F (a close under the B line with RSI <= 30), wait for a small change of character: a candle that closes
   above the highs of the last `n` candles. BUY at that close (often still under the line = better price). Stop $3 under
   the F low (or fixed $30). Replaces the plain "after F" buy stop at the line.
2) DEEPER: the at-line limit is placed $x beyond the line (BUY: B - x), better price; same $30 stop from the fill.
3) VOLUME: tick volume of the F candles vs the 60-candle average (high volume = selling climax?)."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.apostle as A, research.owner_af_more as M, research.owner_af_run as R, research.owner_af_rebuy as RB, research.wonder as W
import research.owner_levels as O

def load(f):
    d = pd.read_csv(f, sep='\t'); d.index = pd.to_datetime(d['<DATE>'] + ' ' + d['<TIME>'], format='%Y.%m.%d %H:%M:%S')
    d = d.rename(columns={'<OPEN>': 'o', '<HIGH>': 'h', '<LOW>': 'l', '<CLOSE>': 'c', '<SPREAD>': 'sp', '<TICKVOL>': 'v'})[['o', 'h', 'l', 'c', 'sp', 'v']]
    d['sp'] = d['sp'] / 100.0; return d

def choch(m1, st, n=3, buf=3.0, fixed=None, which='after F', touch=False):
    """which: setups to convert ('after F' or 'at line'). touch=True: the zone starts when price TOUCHES the line
    (for at-line setups) instead of closing under it."""
    """new entries for the 'after F' setups (one per setup); returns rows like st with e and stop."""
    o, h, l, c, sp = (m1[x].to_numpy() for x in ('o', 'h', 'l', 'c', 'sp')); t = m1.index; r = W.rsi(c); out = []
    for q in st[st.how == which].drop_duplicates(subset=['line', 'd']).itertuples():
        d, line = q.d, q.line; j = t.searchsorted(q.E[2]) + 1; jend = t.searchsorted(q.E[2] + pd.Timedelta(hours=24))
        fz = False; rs = False; ext = None
        while j < min(jend, len(t)):
            if (d == 1 and l[j] < q.C[1]) or (d == -1 and h[j] > q.C[1]): break
            if (d == 1 and c[j] < line) or (d == -1 and c[j] > line): fz = True
            if touch and ((d == 1 and l[j] <= line) or (d == -1 and h[j] >= line)): fz = True
            if (d == 1 and r[j] <= 30) or (d == -1 and r[j] >= 70): rs = True
            if fz: ext = (l[j] if ext is None else min(ext, l[j])) if d == 1 else (h[j] if ext is None else max(ext, h[j]))
            if fz and rs and j > n and ((d == 1 and c[j] > h[j - n:j].max()) or (d == -1 and c[j] < l[j - n:j].min())):
                if not (12 <= t[j].hour <= 15):
                    e = c[j] + (sp[j] if d == 1 else 0)
                    stop = e - d * fixed if fixed else ext - d * buf
                    out.append(dict(t=t[j] + pd.Timedelta(minutes=1), d=d, line=line, how='choch ' + which, e=e, stop=stop, A=q.A, B=q.B, C=q.C, E=q.E))
                break
            j += 1
    return pd.DataFrame(out)

if __name__ == '__main__':
    m = load('data/XAUUSDb_M1_2025-12_2026-11.csv'); st = M.setups(m, '2026-01-05', '2026-11-26', **RB.K)
    def show(name, s, **kw):
        t = R.sim(m, s.sort_values('t').reset_index(drop=True), **kw); may = t[(t.t >= '2026-05-01') & (t.t < '2026-06-01')]
        print(f'{name:38s} May {round(may.pnl.sum()):+5d} ({len(may)})  year {R.stats(t)}', t.set_index('t').pnl.resample('ME').sum().round().astype(int).tolist())
    show('base', st, sl=30, trail=10, arm=20)
    for n in (3, 5):
        for fx in (None, 30):
            ch = choch(m, st, n=n, fixed=fx); s = pd.concat([st[st.how == 'at line'].assign(stop=np.nan), ch])
            show(f'CHOCH n={n} stop={"F-3" if fx is None else "$30"}', s, sl=30, trail=10, arm=20)
    for x in (1, 2, 3, 5):
        s = st.copy(); s['e'] = np.where(s.how == 'at line', s.e - s.d * x, s.e)
        # only keep at-line trades whose deeper limit really filled within 60 min
        ok = []
        for q in s.itertuples():
            if q.how != 'at line': ok.append(True); continue
            seg = m.loc[q.t:q.t + pd.Timedelta(minutes=60)]
            ok.append(bool(((seg.l + seg.sp) <= q.e).any()) if q.d == 1 else bool((seg.h >= q.e).any()))
        s = s[ok]
        # move the entry time to the real fill bar
        tt = []
        for q in s.itertuples():
            if q.how != 'at line': tt.append(q.t); continue
            seg = m.loc[q.t:q.t + pd.Timedelta(minutes=60)]; hit = ((seg.l + seg.sp) <= q.e) if q.d == 1 else (seg.h >= q.e)
            tt.append(seg.index[hit.to_numpy().argmax()])
        s['t'] = tt; show(f'DEEPER at-line limit ${x}', s, sl=30, trail=10, arm=20)

def choch_all(m1, S, E, lo=35, hi=65, tf=1, ac_min=3.0, n=5, fixed=30, skip=((12, 15),), max_h=24, **_):
    """CHOCH entries WITHOUT look-ahead (fix 1 Dec 2026): `choch` only used setups that LATER had an 'after F' entry at
    the line (future info). Here every valid A-B-C-E structure is scanned: after E, a close beyond the B line (F) and
    RSI <= 30 (>= 70 sell), then a close above the last `n` highs -> entry at that close, stop $fixed."""
    b = O.bars(m1, tf); sw, _r = M.swings(b, lo, hi)
    o, h, l, c, sp = (m1[x].to_numpy() for x in ('o', 'h', 'l', 'c', 'sp')); t = m1.index; r = W.rsi(c); out = []
    S, E = pd.Timestamp(S), pd.Timestamp(E)
    for k in range(3, len(sw)):
        A_, B_, C_, E_ = sw[k - 3], sw[k - 2], sw[k - 1], sw[k]; d = 1 if E_[0] == 'high' else -1
        ok = (A_[0] == 'low' and C_[1] < A_[1] - ac_min and E_[1] > B_[1]) if d == 1 else (A_[0] == 'high' and C_[1] > A_[1] + ac_min and E_[1] < B_[1])
        if not ok or not (S <= E_[2] < E): continue
        line = B_[1]; j = t.searchsorted(E_[2]) + 1; jend = t.searchsorted(E_[2] + pd.Timedelta(hours=max_h)); fz = rs = False
        while j < min(jend, len(t) - 1):
            if (d == 1 and l[j] < C_[1]) or (d == -1 and h[j] > C_[1]): break
            if (d == 1 and c[j] < line) or (d == -1 and c[j] > line): fz = True
            if (d == 1 and r[j] <= 30) or (d == -1 and r[j] >= 70): rs = True
            if fz and rs and j > n and ((d == 1 and c[j] > h[j - n:j].max()) or (d == -1 and c[j] < l[j - n:j].min())):
                tt = t[j] + pd.Timedelta(minutes=1)
                if not any(a <= tt.hour <= z for a, z in skip):
                    e = c[j] + (sp[j] if d == 1 else 0)
                    out.append(dict(t=tt, d=d, line=line, how='choch', e=e, stop=e - d * fixed, A=A_, B=B_, C=C_, E=E_))
                break
            j += 1
    return pd.DataFrame(out)
