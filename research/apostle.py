"""Owner's APOSTLE AI v1.1 EA (29 Nov 2026) rebuilt in Python, then mixed with Chosen / +Both as its own engine.
Ribbon = EMA100 +- 1 ATR on the chart timeframe: close above -> trend BUY, below -> SELL (kept until the other side).
Entries (next bar open): trend start (trend just flipped) or PULL BACK (low touched EMA21 + 0.3 ATR in the last 6 bars,
then a bullish close above EMA21 and above the previous high). Filters: strength >= 55, ADX >= 20, H1 EMA50 vs EMA200,
hours 7-19 server, max 3 per side, 6-bar cooldown for pullbacks, 1 ATR gap from the last entry, AI filter (online
logistic model, 8 features, learns from its own closed trades after 20 warm-up trades). Exits: stop 3 ATR, no target,
trail once +3 ATR at 3.5 ATR behind price, close all on a trend flip. Fixed 0.01 (risk % off), spread from the data.
Stops checked on M1 inside each bar. Arg: 2026 or 2025; optional TF in minutes (default 15)."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd

Y = sys.argv[1] if len(sys.argv) > 1 else '2026'
TF = int(sys.argv[2]) if len(sys.argv) > 2 else 15
FILE = 'data/XAUUSDb_M1_2025-12_2026-11.csv' if Y == '2026' else 'data/XAUUSDb_M1_2025-01_2025-08.csv'
S, E = ('2026-01-01', '2026-11-26') if Y == '2026' else ('2025-02-01', '2025-08-01')

def load():
    d = pd.read_csv(FILE, sep='\t')
    d.index = pd.to_datetime(d['<DATE>'] + ' ' + d['<TIME>'], format='%Y.%m.%d %H:%M:%S')
    d = d.rename(columns={'<OPEN>': 'o', '<HIGH>': 'h', '<LOW>': 'l', '<CLOSE>': 'c', '<SPREAD>': 'sp'})[['o', 'h', 'l', 'c', 'sp']]
    d['sp'] = d['sp'] / 100.0
    return d

def wilder(x, n): return pd.Series(x).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
def ema(x, n): return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()

def indicators(b, line=100, fastp=21):
    o, h, l, c = (b[k].to_numpy() for k in 'ohlc')
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    atr = pd.Series(tr).rolling(14).mean().to_numpy()            # MT5 iATR = simple average of TR
    up = h - np.r_[h[0], h[:-1]]; dn = np.r_[l[0], l[:-1]] - l
    pdm = np.where((up > dn) & (up > 0), up, 0.0); mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
    atrw = wilder(tr, 14); pdi = 100 * wilder(pdm, 14) / atrw; mdi = 100 * wilder(mdm, 14) / atrw
    dx = 100 * abs(pdi - mdi) / np.maximum(pdi + mdi, 1e-9); adx = wilder(dx, 14)
    ch = np.diff(c, prepend=c[0]); g = wilder(np.maximum(ch, 0), 14); ls = wilder(np.maximum(-ch, 0), 14)
    rsi = 100 - 100 / (1 + g / np.maximum(ls, 1e-9))
    return dict(o=o, h=h, l=l, c=c, ema=ema(c, line), fast=ema(c, fastp), atr=atr, adx=adx, pdi=pdi, mdi=mdi, rsi=rsi)

clamp = lambda v, a, b: min(max(v, a), b)

def run(m1=None, use_ai=True, htf=True, tp=0.0, trail=True, flip=True, hours=(7, 20), sl=3.0, skip=None, minstr=55, line=100, band=1.0, maxside=3, tstart=3.0, tdist=3.5, minadx=20, pull_on=True, start_on=True, cooldown=6, maxrisk=0.0, riskmode='skip', dayloss=0.0, lossrun=0, blockhours=()):
    m1 = load() if m1 is None else m1
    b = m1.resample(f'{TF}min', label='left', closed='left').agg(dict(o='first', h='max', l='min', c='last', sp='first')).dropna()
    I = indicators(b, line); o, h, l, c, em, fa, at = I['o'], I['h'], I['l'], I['c'], I['ema'], I['fast'], I['atr']
    n = len(b); t = b.index
    tr = np.zeros(n, int); st = 0
    for i in range(n):
        if np.isnan(at[i]): continue
        if c[i] > em[i] + band * at[i]: st = 1
        elif c[i] < em[i] - band * at[i]: st = -1
        tr[i] = st
    H = m1['c'].resample('60min', label='left', closed='left').last().dropna()
    hdir = pd.Series(np.sign(ema(H.to_numpy(), 50) - ema(H.to_numpy(), 200)), index=H.index + pd.Timedelta(minutes=60))
    hd = hdir.reindex(t, method='ffill').fillna(0).to_numpy()   # last CLOSED H1 bar
    # M1 arrays for stop checks inside each bar
    mh, ml, ms = m1['h'].to_numpy(), m1['l'].to_numpy(), m1['sp'].to_numpy(); mt = m1.index
    start_m1 = np.searchsorted(mt.values, t.values)
    w = np.array([0.0, 0.9, 0.4, -0.2, 0.2, 0.3, 0.1, 0.3]); aiN = 0; pavg = [0.0, 0.0]
    eqpk = [0.0, 0.0]; run.open_dd = eqpk; meta = []; run.meta = meta; dayp = {}; streak = [0]
    lastloss_day = lambda: out[-1][1].date() if out else None
    open_ = []; out = []; last_entry = {1: -10**9, -1: -10**9}; last_px = {1: 0.0, -1: 0.0}

    def strength(d, s):
        a = at[s]; u, lo = em[s] + band * a, em[s] - band * a; v = 0.0
        if d > 0: v += 35 if c[s] > u else (15 if c[s] > em[s] else 0)
        else: v += 35 if c[s] < lo else (15 if c[s] < em[s] else 0)
        if tr[s] == d: v += 10
        v += 20 * clamp(d * (em[s] - em[s - 5]) / (5 * a) / 0.10, 0, 1)
        if d * (I['pdi'][s] - I['mdi'][s]) > 0: v += 15 * clamp(I['adx'][s] / 40, 0, 1)
        v += 10 * clamp(d * (I['rsi'][s] - 50) / 20, 0, 1)
        if d * (fa[s] - em[s]) > 0: v += 10
        return clamp(v, 0, 100)

    def touched(d, s):
        for k in range(s, s - 6, -1):
            if d > 0 and l[k] <= fa[k] + 0.3 * at[s]: return True
            if d < 0 and h[k] >= fa[k] - 0.3 * at[s]: return True
        return False

    def pullsig(d, s):
        if tr[s] != d or not touched(d, s): return False
        if d > 0: return c[s] > o[s] and c[s] > fa[s] and c[s] > h[s - 1]
        return c[s] < o[s] and c[s] < fa[s] and c[s] < l[s - 1]

    def feats(d, pull, stg, s):
        a = at[s]; rng = h[s] - l[s]
        return np.array([1.0, (stg - 50) / 50, clamp(d * (em[s] - em[s - 5]) / (5 * a) / 0.10, -1, 1),
                         clamp((d * (c[s] - em[s]) / a - 2) / 2, -1, 1), clamp((I['adx'][s] - 25) / 25, -1, 1),
                         clamp(d * (I['rsi'][s] - 50) / 25, -1, 1), 1.0 if pull else -1.0,
                         clamp(d * (c[s] - o[s]) / rng if rng > 0 else 0, -1, 1)])

    def close(p, i_m1, px):
        nonlocal w, aiN
        pnl = (px - p['e']) * p['d'] - 0.0
        out.append((p['t'], mt[min(i_m1, len(mt) - 1)], pnl)); meta.append((p['t'], p.get('d'), p.get('kind'), p.get('k'), pnl)); dk = mt[min(i_m1, len(mt) - 1)].date(); dayp[dk] = dayp.get(dk, 0.0) + pnl
        streak[0] = streak[0] + 1 if pnl <= 0 else 0
        z = clamp(float(w @ p['x']), -20, 20); pr = 1 / (1 + np.exp(-z)); y = 1.0 if pnl > 0 else 0.0
        w = np.clip(w + 0.05 * (y - pr) * p['x'], -3, 3); aiN += 1

    for i in range(110, n - 1):
        s = i - 1                                   # last closed bar; we act at the open of bar i
        a = at[s]
        if np.isnan(a) or a <= 0: continue
        bid = o[i]; ask = o[i] + b['sp'].iloc[i]
        # exit on flip, then trail (at the bar open)
        keep = []
        for p in open_:
            if flip and p['d'] * tr[s] < 0: close(p, start_m1[i], bid if p['d'] > 0 else ask); continue
            if trail and p['d'] > 0 and bid - p['e'] >= tstart * a:
                ns = bid - tdist * a
                if ns > p['sl'] + 0.1 * a: p['sl'] = ns
            if trail and p['d'] < 0 and p['e'] - ask >= tstart * a:
                ns = ask + tdist * a
                if ns < p['sl'] - 0.1 * a: p['sl'] = ns
            keep.append(p)
        open_ = keep
        # signals
        d = tr[s]
        blocked = (dayloss > 0 and dayp.get(t[i].date(), 0.0) <= -dayloss) or (lossrun > 0 and streak[0] >= lossrun and t[i].date() == lastloss_day())
        if d != 0 and S <= str(t[i]) < E and not blocked:
            stg = strength(d, s); start = tr[s - 1] != d; pull = (not start) and pullsig(d, s)
            x = feats(d, pull, stg, s); pr = 1 / (1 + np.exp(-clamp(float(w @ x), -20, 20)))
            c1 = stg >= minstr and I['adx'][s] >= minadx; c3 = (start and start_on) or (pull and pull_on)
            if c1 and c3:
                ti = 0 if start else 1; pavg[ti] = pr if pavg[ti] <= 0 else 0.98 * pavg[ti] + 0.02 * pr
            c4 = (not use_ai) or aiN < 20 or pr >= pavg[0 if start else 1] * 0.95
            hr = t[i].hour; c5 = hours[0] <= hr < hours[1] and (skip is None or not (skip[0] <= hr < skip[1])) and hr not in blockhours and ((not htf) or hd[i] == d)
            cnt = sum(1 for p in open_ if p['d'] == d); px = ask if d > 0 else bid
            gap = cnt == 0 or abs(px - last_px[d]) >= a
            cool = i - last_entry[d] >= cooldown
            c6 = cnt < maxside and gap and (start or cool)
            if c1 and c3 and c4 and c5 and c6:
                rk = sl * a; go = True
                if maxrisk > 0 and rk > maxrisk:
                    if riskmode == 'skip': go = False
                    rk = maxrisk
                if go: open_.append(dict(t=t[i], d=d, kind='start' if start else 'pull', k=cnt + 1, e=px, sl=px - d * rk, x=x, tp=(px + d * tp * a) if tp > 0 else None)); last_entry[d] = i; last_px[d] = px
        # stops inside bar i on M1 (until the next bar open)
        a0, a1 = start_m1[i], start_m1[i + 1]; keep = []
        for p in open_:
            seg = (ml[a0:a1] <= p['sl']) if p['d'] > 0 else (mh[a0:a1] + ms[a0:a1] >= p['sl'])
            tg = np.zeros(a1 - a0, bool)
            if p['tp'] is not None: tg = (mh[a0:a1] >= p['tp']) if p['d'] > 0 else (ml[a0:a1] + ms[a0:a1] <= p['tp'])
            ks = int(np.argmax(seg)) if seg.any() else 10**9; kt = int(np.argmax(tg)) if tg.any() else 10**9
            if ks < 10**9 and ks <= kt: close(p, a0 + ks, p['sl']); continue
            if kt < 10**9: close(p, a0 + kt, p['tp']); continue
            keep.append(p)
        open_ = keep
        if a1 > a0:                                   # equity with open trades at the worst M1 price of this bar
            fl = sum(((ml[a0:a1].min() - p['e']) if p['d'] > 0 else (p['e'] - (mh[a0:a1] + ms[a0:a1]).max())) for p in open_)
            eqv = sum(q[2] for q in out) + fl; eqpk[0] = max(eqpk[0], sum(q[2] for q in out)); eqpk[1] = max(eqpk[1], eqpk[0] - eqv)
    return sorted((pd.Timestamp(a), pd.Timestamp(b_), float(p)) for a, b_, p in out if S <= str(a) < E)

def stats(X):
    if not X: return dict(Profit=0, Trades=0, Win=0, MinBal=0, months=[])
    s = pd.Series([q[2] for q in X], index=[q[1] for q in X]).sort_index()
    eq = s.cumsum().to_numpy(); mb = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min() if len(s) else 0
    m = s.resample('ME').sum().round().astype(int)
    return dict(Profit=round(s.sum()), Trades=len(s), Win=round(100 * (s > 0).mean()) if len(s) else 0, MinBal=round(mb),
                months=m.tolist())

if __name__ == '__main__':
    m1 = load()
    for ai in (True, False):
        X = run(m1, use_ai=ai)
        print(Y, f'M{TF}', 'AI on' if ai else 'AI off', stats(X), flush=True)
