"""Owner 23 Dec: a trade going AGAINST us is usually forming the opposite trade: inside the move against a buy look for a
red engulfing (owner's engulfing) + 3 red candles -> close the buy, SELL (mirror for sells). Pictures of the deep plays.
The engulfing must come while the trade is in loss (close below entry for a buy). Marks: entry, engulfing, 3 candles, new trade.
M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_m5/against_flip_pic.py N [N ...]"""
import sys, contextlib, io; ns = [int(v) for v in sys.argv[1:]]; sys.argv = ['x', '2026-12']
sys.path[:0] = ['.', 'research', 'research/owner_m5']
with contextlib.redirect_stdout(io.StringIO()):
    import simple_signs as ss
b, o, h, l, c, ix, T, UP, DN = ss.b, ss.o, ss.h, ss.l, ss.c, ss.ix, ss.T, ss.UP, ss.DN
for n_ in ns:
    r = T[T.n == n_].iloc[0]; k = int(r.t); x = int(r.x); E = c[k]
    oeng = DN if x == 1 else UP; ocol = (lambda j: c[j] < o[j]) if x == 1 else (lambda j: c[j] > o[j])
    e = f = None
    for j in range(k + 1, min(len(c), k + 288)):
        if (x == 1 and h[j] >= E + 10) or (x == -1 and l[j] <= E - 10): break      # TP first: nothing to fix
        if e is None and oeng(j) and (c[j] - E) * x < 0: e = j
        elif e is not None and oeng(j) and j > e: e = j if f is None else e
        if e is not None and j >= e + 3 and ocol(j) and ocol(j - 1) and ocol(j - 2): f = j; break
    end = min(len(c) - 1, (f or k) + 70); i0 = max(0, k - 25); d = b.iloc[i0:end + 1]; n = len(d)
    W, H, P = 1100, 540, 60; hi, lo = d.high.max() + 1, d.low.min() - 1
    X = lambda i: P + (i - i0 + .5) * (W - 2 * P) / n; Y = lambda v: 45 + (hi - v) * (H - 90) / (hi - lo); bw = max(2, (W - 2 * P) / n * .6)
    sv = ['<rect width="100%" height="100%" fill="#fff"/>']
    for q, (t, rw) in enumerate(d.iterrows()):
        i = i0 + q; col = '#1a7f37' if rw.close >= rw.open else '#c22'
        sv.append(f'<line x1="{X(i):.1f}" y1="{Y(rw.high):.1f}" x2="{X(i):.1f}" y2="{Y(rw.low):.1f}" stroke="{col}"/><rect x="{X(i)-bw/2:.1f}" y="{Y(max(rw.open, rw.close)):.1f}" width="{bw:.1f}" height="{max(1, Y(min(rw.open, rw.close)) - Y(max(rw.open, rw.close))):.1f}" fill="{col}"/>')
        if t.minute == 0 and t.hour % 2 == 0: sv.append(f'<text x="{X(i)-14:.1f}" y="{H-8}" font-size="11" fill="#777">{t:%H:%M}</text>')
    side, oside = ('BUY', 'SELL') if x == 1 else ('SELL', 'BUY')
    sv.append(f'<line x1="{X(k):.1f}" y1="{Y(E):.1f}" x2="{W-P}" y2="{Y(E):.1f}" stroke="#000" stroke-width="2"/><text x="{X(k)-10:.1f}" y="{Y(E)-10:.1f}" font-size="15" font-weight="bold">{side} entry ({r.kind})</text>')
    if e is not None:
        sv.append(f'<rect x="{X(e)-7:.1f}" y="{Y(h[e])-4:.1f}" width="14" height="{Y(l[e])-Y(h[e])+8:.1f}" fill="none" stroke="#e69500" stroke-width="3"/><text x="{X(e)-40:.1f}" y="{(Y(h[e])-10) if x == 1 else (Y(l[e])+22):.1f}" font-size="13" font-weight="bold" fill="#e69500">{"red" if x == 1 else "green"} engulfing</text>')
    if f is not None:
        col = '#c22' if x == 1 else '#1a7f37'
        sv.append(f'<rect x="{X(f-2)-7:.1f}" y="{Y(max(h[f-2:f+1]))-4:.1f}" width="{X(f)-X(f-2)+14:.1f}" height="{Y(min(l[f-2:f+1]))-Y(max(h[f-2:f+1]))+8:.1f}" fill="none" stroke="#7c3aed" stroke-width="3"/>'
                  f'<polygon points="{X(f)+8:.1f},{Y(c[f]):.1f} {X(f)+20:.1f},{Y(c[f])-7:.1f} {X(f)+20:.1f},{Y(c[f])+7:.1f}" fill="{col}"/><text x="{X(f)+24:.1f}" y="{Y(c[f])+5:.1f}" font-size="15" font-weight="bold" fill="{col}">close {side}, {oside} here</text>')
    sv.append(f'<text x="{P}" y="26" font-size="17" font-weight="bold">{ix[k]:%a %d %b %Y %H:%M}: {side} going against us, then the {oside.lower()} sign (5-minute)</text>')
    open(f'research/owner_m5/against_{n_}.html', 'w').write(f'<html><body style="margin:0"><svg width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg" font-family="Arial">' + ''.join(sv) + '</svg></body></html>')
    print(n_, ix[k], r.kind, side, '| engulfing', ix[e] if e is not None else None, '| 3 candles', ix[f] if f is not None else None,
          '| price 3 h later vs flip close', round((c[min(len(c)-1, f + 36)] - c[f]) * -x, 1) if f is not None else None)
