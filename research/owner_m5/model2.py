"""Model picture with candles (not real prices) for the owner: buy zone, price back below the line, reversal sell."""
# (open, close) per candle; wicks added automatically. Price units = $.
C = [(100,104),(104,102),(102,107),(107,110),(110,108),(108,106),          # rally, break above the line (line = 105)
     (106,105.5),(105.2,108.5),(109,111),(111,113),(113,115),              # 7: green ENGULFING, 8-10: 3 green -> BUY at 115
     (115,113),(113,110),(110,106),                                        # pull back, limit at 105 ($10 below) touched next
     (106,104),(104,102),(102,104),(104,103),                              # back BELOW the line (105)
     (103.5,104.6),(104.8,101),(101,99),(99,97),(97,95),                   # 18: red ENGULFING, 19-21: 3 red -> SELL at 95
     (95,93),(93,90),(90,88),(88,85),(85,84)]
L = 105; BUY_I, SELL_I = 10, 22; ENG_G, ENG_R = 7, 19
W, H, P = 1100, 600, 60; n = len(C); hi, lo = 120, 80
X = lambda i: P + (i + .5) * (W - 2 * P) / n; Y = lambda v: 60 + (hi - v) * (H - 120) / (hi - lo); bw = (W - 2 * P) / n * .6
sv = ['<rect width="100%" height="100%" fill="#fff"/>', f'<text x="{P}" y="34" font-size="20" font-weight="bold">Model with candles (not real prices)</text>']
sv.append(f'<line x1="{P}" y1="{Y(L)}" x2="{W-P}" y2="{Y(L)}" stroke="#e69500" stroke-width="3" stroke-dasharray="10,6"/><text x="{P+4}" y="{Y(L)-8}" font-size="15" font-weight="bold" fill="#e69500">ZONE LINE</text>')
for i, (o, c) in enumerate(C):
    hh, ll = max(o, c) + .8, min(o, c) - .8
    if i in (ENG_G, ENG_R): hh, ll = max(o, c) + 1.2, min(o, c) - 1.2
    col = '#1a7f37' if c > o else '#c22'
    sv.append(f'<line x1="{X(i):.1f}" y1="{Y(hh):.1f}" x2="{X(i):.1f}" y2="{Y(ll):.1f}" stroke="{col}" stroke-width="2"/><rect x="{X(i)-bw/2:.1f}" y="{Y(max(o,c)):.1f}" width="{bw:.1f}" height="{max(2, Y(min(o,c)) - Y(max(o,c))):.1f}" fill="{col}"/>')
def box(i0, i1, col, txt, below):
    ys = [Y(max(C[j]) + 1.5) for j in range(i0, i1 + 1)] + [Y(min(C[j]) - 1.5) for j in range(i0, i1 + 1)]
    sv.append(f'<rect x="{X(i0)-bw:.1f}" y="{min(ys):.1f}" width="{X(i1)-X(i0)+2*bw:.1f}" height="{max(ys)-min(ys):.1f}" fill="none" stroke="{col}" stroke-width="2.5"/>')
    sv.append(f'<text x="{X(i0)-bw:.1f}" y="{(max(ys)+20) if below else (min(ys)-8):.1f}" font-size="14" font-weight="bold" fill="{col}">{txt}</text>')
box(ENG_G, ENG_G, '#e69500', 'engulfing', True); box(ENG_G + 1, BUY_I, '#1a7f37', '3 green', False)
box(ENG_R, ENG_R, '#e69500', 'red engulfing', False); box(ENG_R + 1, SELL_I, '#c22', '3 red', True)
def mark(i, v, txt, col):
    sv.append(f'<polygon points="{X(i)+bw:.1f},{Y(v):.1f} {X(i)+bw+14:.1f},{Y(v)-8:.1f} {X(i)+bw+14:.1f},{Y(v)+8:.1f}" fill="{col}"/><text x="{X(i)+bw+18:.1f}" y="{Y(v)+5:.1f}" font-size="15" font-weight="bold" fill="{col}">{txt}</text>')
mark(BUY_I, 115, 'BUY 1', '#1a7f37'); mark(13, 105, 'limit BUY ($10 below)', '#1d4ed8'); mark(SELL_I, 95, 'SELL (hold the buys)', '#c22')
sv.append(f'<line x1="{X(BUY_I)}" y1="{Y(95)}" x2="{X(17)}" y2="{Y(95)}" stroke="#c22" stroke-dasharray="4,4"/><text x="{X(BUY_I)}" y="{Y(95)+18}" font-size="13" fill="#c22">buy stop $20</text>')
sv.append(f'<text x="{X(15)-20}" y="{Y(L)+40}" font-size="14" font-weight="bold" fill="#7c3aed">back below the line = look for reversal</text>')
open('research/owner_m5/model2.html', 'w').write(f'<html><body style="margin:0"><svg width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg" font-family="Arial">' + ''.join(sv) + '</svg></body></html>')
