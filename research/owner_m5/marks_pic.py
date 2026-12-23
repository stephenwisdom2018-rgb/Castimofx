"""Generic 5-minute picture with marked trades. Usage:
M1_FILE=... python research/owner_m5/marks_pic.py OUT START END "TITLE" "time|price|label|color" ..."""
import sys; sys.path[:0] = ['.', 'research', 'research/owner_m5']
import numpy as np, pandas as pd
from owner_ae15 import load
import structure1 as st
out, t0, t1, title = sys.argv[1:5]; mk = [m.split('|') for m in sys.argv[5:]]
b = st.m5(load()); d = b.loc[t0:t1]; ix = d.index; o, h, l, c = (d[k].to_numpy() for k in ('open', 'high', 'low', 'close'))
W, H, P = 1100, 560, 60; vals = [float(m[1]) for m in mk]; hi, lo = max(h.max(), *vals) + 3, min(l.min(), *vals) - 3; n = len(d)
X = lambda i: P + (i + .5) * (W - 2 * P) / n; Y = lambda v: 45 + (hi - v) * (H - 90) / (hi - lo); bw = max(1.5, (W - 2 * P) / n * .6)
sv = ['<rect width="100%" height="100%" fill="#fff"/>']
for i in range(n):
    col = '#1a7f37' if c[i] >= o[i] else '#c22'
    sv.append(f'<line x1="{X(i):.1f}" y1="{Y(h[i]):.1f}" x2="{X(i):.1f}" y2="{Y(l[i]):.1f}" stroke="{col}"/><rect x="{X(i)-bw/2:.1f}" y="{Y(max(o[i], c[i])):.1f}" width="{bw:.1f}" height="{max(1, Y(min(o[i], c[i])) - Y(max(o[i], c[i]))):.1f}" fill="{col}"/>')
    if ix[i].minute == 0 and ix[i].hour % 2 == 0: sv.append(f'<text x="{X(i)-30:.1f}" y="{H-8}" font-size="11" fill="#777">{ix[i]:%d %b %H:%M}</text>')
for t, v, txt, col in mk:
    i = ix.get_indexer([pd.Timestamp(t)], method='nearest')[0]; v = float(v)
    sv.append(f'<line x1="{X(i):.1f}" y1="{Y(v):.1f}" x2="{W-P}" y2="{Y(v):.1f}" stroke="{col}" stroke-width="1" stroke-dasharray="4,4"/>'
              f'<polygon points="{X(i)-8:.1f},{Y(v):.1f} {X(i)+6:.1f},{Y(v)-7:.1f} {X(i)+6:.1f},{Y(v)+7:.1f}" fill="{col}"/><text x="{X(i)+10:.1f}" y="{Y(v)-6:.1f}" font-size="13" font-weight="bold" fill="{col}">{txt} {v:.2f}</text>')
it = int(np.argmax(h)); sv.append(f'<circle cx="{X(it):.1f}" cy="{Y(h[it]):.1f}" r="6" fill="#000"/><text x="{X(it)-60:.1f}" y="{Y(h[it])-10:.1f}" font-size="14" font-weight="bold">top {h[it]:.2f}</text>')
sv.append(f'<text x="{P}" y="26" font-size="17" font-weight="bold">{title}</text>')
open(out, 'w').write(f'<html><body style="margin:0"><svg width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg" font-family="Arial">' + ''.join(sv) + '</svg></body></html>')
