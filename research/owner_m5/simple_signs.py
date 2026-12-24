"""Owner 23 Dec 2026, simple rule at each zone (the line broken at step 5; zone lasts until the next structure's break):
CONTINUATION (line broken UP -> buy): bullish engulfing AT or ABOVE the line (its low not below line - $1), then any
3 green candles in a row (right after or later) -> BUY at the close of the 3rd, TP $10.
REVERSAL (line broken UP -> sell): bearish engulfing that TOUCHES the line or is below it (its low <= line + $1), then
any 3 red in a row -> SELL at the close of the 3rd, TP $10. Line broken DOWN = mirror. First signal of the zone only.
No stop given yet: we record whether $10 came and how far price went against first. Pictures: draw N...
M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_m5/simple_signs.py [MONTH] [draw k1 k2 ...]"""
import sys, re; sys.path.insert(0, '.'); sys.path.insert(0, 'research'); sys.path.insert(0, 'research/owner_m5')
import structure1 as st, pandas as pd
from owner_ae15 import load
b = st.m5(load()); ix = b.index; o, h, l, c = (b[k].to_numpy() for k in ('open', 'high', 'low', 'close'))
# OWNER'S ENGULFING (23 Dec): the candle covers the WHOLE previous candle, body and both wicks (high >= prev high, low <= prev low)
UP = lambda k: c[k] > o[k] and h[k] >= h[k-1] and l[k] <= l[k-1]
DN = lambda k: c[k] < o[k] and h[k] >= h[k-1] and l[k] <= l[k-1]
month = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1][:2] == '20' else '2026-12'
S = st.find(b, month); S.sort(key=lambda s: s['done']); out = []
import os as _os
REVSTRICT = _os.environ.get('REVSTRICT') == '1'   # owner 24 Dec: reversal = engulfing, then 3 candles AFTER it, all closing past the line
ENGOFF = 2 if _os.environ.get('ENGCOUNT') == '1' else 3   # owner 23 Dec: the engulfing counts as the 1st of the 3 candles


def signal(g, kind, L, z0, z1):
    """first (engulf bar, entry bar, direction) of this kind"""
    x = g if kind == 'continuation' else -g; col = (lambda j: c[j] > o[j]) if x == 1 else (lambda j: c[j] < o[j])
    eng = UP if x == 1 else DN
    if kind == 'continuation': where = (lambda j: l[j] >= L - 1) if g == 1 else (lambda j: h[j] <= L + 1)
    else: where = (lambda j: l[j] <= L + 1) if g == 1 else (lambda j: h[j] >= L - 1)
    for e in range(z0, z1):
        if eng(e) and where(e):
            off = 3 if (REVSTRICT and kind == 'reversal') else ENGOFF
            for t in range(e + off, z1 + 1):
                if col(t) and col(t - 1) and col(t - 2):
                    if REVSTRICT and kind == 'reversal' and not all((c[j] > L) if x == 1 else (c[j] < L) for j in (t - 2, t - 1, t)): continue
                    return e, t, x
            return None
    return None


import os
NEWZONE = os.environ.get('NEWZONE') == '1'   # owner 23 Dec: when price closes back past the higher high (lower low), the old line is dead
                                              # and that high (low) becomes the new zone line, broken the other way
def segments(s, z0, z1):
    g = -s['d']; L = s['low'][1]; far = s['top'][1]; a = z0; out_ = []
    while NEWZONE:
        flip = next((k for k in range(a + 1, z1) if (g == -1 and c[k] > far) or (g == 1 and c[k] < far)), None)
        if flip is None: break
        ext = l[a:flip + 1].min() if g == -1 else h[a:flip + 1].max()   # extreme reached in the old segment = next far level
        out_.append((g, L, a, flip)); g, L, far, a = -g, far, ext, flip
    out_.append((g, L, a, z1)); return out_
for n, s in enumerate(S):
  z0_ = s['done']; z1_ = S[n + 1]['done'] if n + 1 < len(S) else len(c) - 1
  if _os.environ.get('ZEND') == 'opp':      # owner 23 Dec test: a new structure in the SAME direction does not end the zone
      z1_ = next((S[m]['done'] for m in range(n + 1, len(S)) if S[m]['d'] != s['d']), len(c) - 1)
  for sg, (g, L, z0, z1) in enumerate(segments(s, z0_, z1_)):
    sigs = [x for x in (signal(g, 'continuation', L, z0, z1), signal(g, 'reversal', L, z0, z1)) if x]
    if not sigs: continue
    e, t, x = min(sigs, key=lambda q: q[1]); kind = 'continuation' if x == g else 'reversal'
    E = c[t]; hit = None; worst = 0
    for k in range(t + 1, min(len(c), t + 288)):
        worst = max(worst, (E - l[k]) if x == 1 else (h[k] - E))
        if (x == 1 and h[k] >= E + 10) or (x == -1 and l[k] <= E - 10): hit = k; break
    out.append(dict(z0=z0, z1=z1, L=L, seg=sg, n=(n + 1) * 10 + sg if NEWZONE else n + 1, kind=kind, side='BUY' if x == 1 else 'SELL', eng=ix[e], entry=ix[t], tp=ix[hit] if hit else None, against=round(worst, 1), s=s, e=e, t=t, hit=hit, x=x, E=E))
# ODD LEVELS (owner 23 Dec, ODD=1): an old pivot low (high) that price broke, came back to from the other side and crossed back
# (it "gave sells and buys") is an odd level; the NEXT close through it starts a new zone in that direction (3643 on 21 Dec).
ODD = _os.environ.get('ODD') == '1'; ODDLOG = []
if ODD and S:
    PH, PL = st.pivots(h, l, st.PIV); a0 = S[0]['done']; a1 = S[-1]['done'] + 288 * 3; dones = sorted(s_['done'] for s_ in S)
    for j, L, typ in [(j, l[j], 'low') for j in PL] + [(j, h[j], 'high') for j in PH]:
        if j < a0 - 288 * 7 or j > a1: continue
        side = 1 if typ == 'low' else -1          # +1 = price above the level
        k = j + st.PIV; crosses = 0; touched = False
        while k < min(len(c) - 1, a1):
            k += 1; now = 1 if c[k] > L else -1
            if now != side:
                crosses += 1; side = now; touched = False
                if crosses >= 3 and k >= a0:      # 1st break, crossed back (odd level), 3rd = new zone
                    g = side; z1 = next((d for d in dones if d > k), len(c) - 1)
                    sig = [x for x in (signal(g, 'continuation', L, k, z1), signal(g, 'reversal', L, k, z1)) if x]
                    ODDLOG.append((str(ix[k])[:16], typ, round(L, 2), 'down' if g == -1 else 'up'))
                    if sig:
                        e, t, x = min(sig, key=lambda q: q[1]); kind = 'continuation' if x == g else 'reversal'
                        out.append(dict(z0=k, z1=z1, L=L, seg=9, n=5000 + len(ODDLOG), kind='odd-' + kind, side='BUY' if x == 1 else 'SELL',
                                        eng=ix[e], entry=ix[t], tp=None, against=0, s=None, e=e, t=t, hit=None, x=x, E=c[t]))
                    break
            if crosses >= 1 and abs(c[k] - L) > 150: break
T = pd.DataFrame(out)
print(month, 'zones', len(S), 'trades', len(T), T.kind.value_counts().to_dict(), '| reached $10', T.tp.notna().sum(),
      '| against before $10: <=5', (T.against <= 5).sum(), '5-20', ((T.against > 5) & (T.against <= 20)).sum(), '>20', (T.against > 20).sum())
print(T[['n', 'kind', 'side', 'eng', 'entry', 'tp', 'against']].to_string(index=False))

if 'draw' in sys.argv:
    for k in map(int, sys.argv[sys.argv.index('draw') + 1:]):
        r = T[T.n == k].iloc[0]; s = dict(r.s); hit_ok = r.hit == r.hit and r.hit is not None; end = r.hit if hit_ok else r.t + 30; s['done'] = max(s['done'], int(end) + 6)
        p = f'research/owner_m5/simple_{k}.html'; st.draw(b, s, p); t = open(p).read()
        t = re.sub(r' -?\d{4}\.\d\d<', '<', t); t = re.sub(r'<circle[^>]*r="7"[^>]*/><text[^>]*>5 break</text>', '', t)
        i0 = max(0, s['hi1'][0] - 15); n_ = min(len(b) - 1, s['done'] + 15) - i0 + 1; W, H, pp = 1100, 520, 55
        d = b.iloc[i0:i0 + n_]; hi_, lo_ = d.high.max() + 1, d.low.min() - 1
        X = lambda i: pp + (i - i0 + 0.5) * (W - 2 * pp) / n_; Y = lambda v: 45 + (hi_ - v) * (H - 90) / (hi_ - lo_)
        col = '#1a7f37' if r.x == 1 else '#c22'
        add = (f'<rect x="{X(r.e)-6:.1f}" y="{Y(h[r.e])-4:.1f}" width="12" height="{Y(l[r.e])-Y(h[r.e])+8:.1f}" fill="none" stroke="#e69500" stroke-width="2.5"/>'
               f'<text x="{X(r.e)-30:.1f}" y="{Y(l[r.e])+20 if r.x == 1 else Y(h[r.e])-10:.1f}" font-size="13" font-weight="bold" fill="#e69500">engulfing</text>'
               f'<rect x="{X(r.t-2)-6:.1f}" y="{Y(max(h[r.t-2:r.t+1]))-4:.1f}" width="{X(r.t)-X(r.t-2)+12:.1f}" height="{Y(min(l[r.t-2:r.t+1]))-Y(max(h[r.t-2:r.t+1]))+8:.1f}" fill="none" stroke="#7c3aed" stroke-width="2.5"/>'
               f'<text x="{X(r.t)+10:.1f}" y="{Y(r.E):.1f}" font-size="14" font-weight="bold" fill="{col}">{r.side} ({r.kind})</text>')
        if hit_ok: add += f'<circle cx="{X(r.hit):.1f}" cy="{Y(r.E + 10 * r.x):.1f}" r="6" fill="{col}"/><text x="{X(int(r.hit))+8:.1f}" y="{Y(r.E + 10 * r.x)+(-8 if r.x == 1 else 18):.1f}" font-size="13" font-weight="bold" fill="{col}">take profit</text>'
        open(p, 'w').write(t.replace('</svg>', add + '</svg>'))
