"""Picture for the owner: 16-17 Dec sells after the switch and the 17 Dec rally (5-minute). Labels only, few words."""
import sys; sys.path[:0] = ['.', 'research', 'research/owner_m5']
import numpy as np
from owner_ae15 import load
import structure1 as st
b = st.m5(load()); d = b.loc['2026-12-16 08:00':'2026-12-17 22:00']; ix = d.index
o, h, l, c = (d[k].to_numpy() for k in ('open', 'high', 'low', 'close'))
at = lambda t: ix.get_loc(t)
def first(cond, s):
    for j in range(s, len(d)):
        if cond(j): return j
re = next(j for j in range(at('2026-12-16 11:25'), len(d)) if abs(c[j] - 3622.43) < 0.01)
z2 = at('2026-12-17 17:00')
marks = [(at('2026-12-16 11:25'), 3656.63, 'SELL 1 (switch)', '#c22'),
         (re, 3622.43, 'SELL 2 (re-entry)', '#c22'),
         (first(lambda j: h[j] >= 3642.43, re + 1), 3642.43, 'limit', '#1d4ed8'),
         (first(lambda j: h[j] >= 3662.43, re + 1), 3662.43, 'limit', '#1d4ed8'),
         (z2, 3662.97, 'SELL (new zone)', '#7c3aed'),
         (first(lambda j: h[j] >= 3682.97, z2 + 1), 3682.97, 'limit', '#1d4ed8'),
         (first(lambda j: h[j] >= 3702.97, z2 + 1), 3702.97, 'limit', '#1d4ed8')]
W, H, P = 1100, 560, 60; hi, lo = h.max() + 3, l.min() - 3; n = len(d)
X = lambda i: P + (i + .5) * (W - 2 * P) / n; Y = lambda v: 45 + (hi - v) * (H - 90) / (hi - lo); bw = max(1.5, (W - 2 * P) / n * .6)
sv = ['<rect width="100%" height="100%" fill="#fff"/>']
for i in range(n):
    col = '#1a7f37' if c[i] >= o[i] else '#c22'
    sv.append(f'<line x1="{X(i):.1f}" y1="{Y(h[i]):.1f}" x2="{X(i):.1f}" y2="{Y(l[i]):.1f}" stroke="{col}"/><rect x="{X(i)-bw/2:.1f}" y="{Y(max(o[i], c[i])):.1f}" width="{bw:.1f}" height="{max(1, Y(min(o[i], c[i])) - Y(max(o[i], c[i]))):.1f}" fill="{col}"/>')
    if ix[i].minute == 0 and ix[i].hour % 3 == 0: sv.append(f'<text x="{X(i)-30:.1f}" y="{H-8}" font-size="11" fill="#777">{ix[i]:%d %b %H:%M}</text>')
for i, v, txt, col in marks:
    sv.append(f'<polygon points="{X(i)-8:.1f},{Y(v):.1f} {X(i)+6:.1f},{Y(v)-7:.1f} {X(i)+6:.1f},{Y(v)+7:.1f}" fill="{col}"/><text x="{X(i)+10:.1f}" y="{Y(v)+5:.1f}" font-size="13" font-weight="bold" fill="{col}">{txt} {v:.2f}</text>')
ib, it = int(np.argmin(l)), int(np.argmax(h))
sv.append(f'<circle cx="{X(ib):.1f}" cy="{Y(l[ib]):.1f}" r="6" fill="#000"/><text x="{X(ib)-40:.1f}" y="{Y(l[ib])+22:.1f}" font-size="14" font-weight="bold">bottom {l[ib]:.2f}</text>')
sv.append(f'<circle cx="{X(it):.1f}" cy="{Y(h[it]):.1f}" r="6" fill="#000"/><text x="{X(it)-150:.1f}" y="{Y(h[it])-8:.1f}" font-size="14" font-weight="bold">top {h[it]:.2f}</text>')
sv.append(f'<text x="{P}" y="26" font-size="17" font-weight="bold">16-17 Dec 2026 (server), 5-minute: the sells</text>')
open('research/owner_m5/pic_16_17dec.html', 'w').write(f'<html><body style="margin:0"><svg width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg" font-family="Arial">' + ''.join(sv) + '</svg></body></html>')
print([(str(ix[i])[5:16], v, t) for i, v, t, _ in marks])
