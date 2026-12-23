"""Picture: a simple-sign trade with its stop at the previous swing low (buy) / high (sell), M5 pivots PIVN=5 known at entry.
Shows entry, $10 TP, limits $20/$40 (only if above the stop), and the stop line. No numbers on the price labels.
M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_m5/prevsl_pic.py N  (N = play number in simple_signs, Dec)"""
import sys, contextlib, io; n_ = int(sys.argv[1]); sys.argv = ['x', '2026-12']
sys.path[:0] = ['.', 'research', 'research/owner_m5']
with contextlib.redirect_stdout(io.StringIO()):
    import simple_signs as ss
st, b, o, h, l, c, ix, T = ss.st, ss.b, ss.o, ss.h, ss.l, ss.c, ss.ix, ss.T
r = T[T.n == n_].iloc[0]; k = int(r.t); x = int(r.x); E = c[k]; N = 5
PH, PL = st.pivots(h, l, N)
if x == 1: j = [q for q in PL if q + N <= k and l[q] < E][-1]; SL = l[j]
else: j = [q for q in PH if q + N <= k and h[q] > E][-1]; SL = h[j]
lims = [p for p in (E - 20 * x, E - 40 * x) if (p - SL) * x > 0]
i0, i1 = max(0, j - 20), min(len(c) - 1, k + 60); d = b.iloc[i0:i1 + 1]; n = len(d)
W, H, P = 1100, 540, 60; hi = max(d.high.max(), E + 12) + 1; lo = min(d.low.min(), SL, *(lims or [SL])) - 2
X = lambda i: P + (i - i0 + .5) * (W - 2 * P) / n; Y = lambda v: 45 + (hi - v) * (H - 90) / (hi - lo); bw = max(2, (W - 2 * P) / n * .6)
sv = ['<rect width="100%" height="100%" fill="#fff"/>']
for q, (t, rw) in enumerate(d.iterrows()):
    i = i0 + q; col = '#1a7f37' if rw.close >= rw.open else '#c22'
    sv.append(f'<line x1="{X(i):.1f}" y1="{Y(rw.high):.1f}" x2="{X(i):.1f}" y2="{Y(rw.low):.1f}" stroke="{col}"/><rect x="{X(i)-bw/2:.1f}" y="{Y(max(rw.open, rw.close)):.1f}" width="{bw:.1f}" height="{max(1, Y(min(rw.open, rw.close)) - Y(max(rw.open, rw.close))):.1f}" fill="{col}"/>')
    if t.minute == 0: sv.append(f'<text x="{X(i)-14:.1f}" y="{H-8}" font-size="11" fill="#777">{t:%H:%M}</text>')
def hline(v, col, txt, dash='6,4', w=2):
    sv.append(f'<line x1="{X(k):.1f}" y1="{Y(v):.1f}" x2="{W-P}" y2="{Y(v):.1f}" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}"/><text x="{W-P-230}" y="{Y(v)-5:.1f}" font-size="14" font-weight="bold" fill="{col}">{txt}</text>')
hline(E + 10 * x, '#1a7f37', 'take profit $10'); hline(E, '#000', ('BUY' if x == 1 else 'SELL') + ' entry', '1,0', 3)
for q, p in enumerate(lims): hline(p, '#1d4ed8', f'limit {q + 2} (${20 * (q + 1)} away)')
hline(SL, '#c22', 'STOP = previous ' + ('low' if x == 1 else 'high'), '1,0', 3)
sv.append(f'<circle cx="{X(j):.1f}" cy="{Y(SL):.1f}" r="7" fill="none" stroke="#c22" stroke-width="3"/><text x="{X(j)-40:.1f}" y="{Y(SL)+(22 if x == 1 else -12):.1f}" font-size="14" font-weight="bold" fill="#c22">previous {"low" if x == 1 else "high"}</text>')
sv.append(f'<text x="{P}" y="26" font-size="17" font-weight="bold">{ix[k]:%a %d %b %Y %H:%M} {r.kind} {"buy" if x == 1 else "sell"}: stop at the previous {"low" if x == 1 else "high"} (5-minute)</text>')
open(f'research/owner_m5/prevsl_{n_}.html', 'w').write(f'<html><body style="margin:0"><svg width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg" font-family="Arial">' + ''.join(sv) + '</svg></body></html>')
print(ix[k], r.kind, x, 'E', E, 'SL', SL, 'dist', round(abs(E - SL), 1), 'limits', lims)
