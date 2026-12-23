"""Owner picture 23 Dec 2026 step 2 (research/owner_examples_23dec/my_reading2.png, confirmed by the owner). 1-minute.
BUY (sell = mirror):
 1. Strong fall: RSI swings (high = leg with RSI 70+, low = leg with RSI 30-), highs A > B > C > D and lows 1 > 2 > 3,
    alternating A 1 B 2 C 3 D (D is known when RSI next reaches 30).
 2. Level 3 = the buy line. Below it price may do anything, any time.
 3. Below level 3: a low L (RSI 30-), a high H (RSI 70+, under level 3), a HIGHER low (the next RSI-30 leg stays above L),
    then price breaks H -> BUY. If the new leg goes below L, that low becomes the new L (start again).
 3b. Inside the zone the low / high / higher low are SMALL 1-minute turning points (3 bars each side, no RSI),
    because price "plays tricks" there; all three and the break must be below level 3.
 4. The zone ends after the buy, after 1 day, or when a newer structure (either side) appears. Price may go above
    level 3 and come back (the formation itself must be below level 3).
VALIDITY ONLY (owner: no money figures). python research/owner_zone3.py 2026-11 [draw N]"""
import sys
sys.path.insert(0, '.'); sys.path.insert(0, 'research')
import numpy as np, pandas as pd
import picture_fresh as pf
from owner_ae15 import load
pf.HI, pf.LO = 70.0, 30.0
NAMES = ['A', '1', 'B', '2', 'C', '3', 'D']
PV = 3

def find(df, month):
    """Zones STAY (owner 23 Dec): each strong fall leaves a buy zone below its level 3 (rising staircase -> sell zone
    above its level 3). Price may leave and come back any time later; when low / high / higher low (small 1-minute
    turning points) form inside the zone and price breaks that high -> BUY. The zone is used up after its trade."""
    h, l, c = (df[k].to_numpy(float) for k in ('high', 'low', 'close'))
    sw = pf.swings(h, l, pf.rsi(c)); ix = df.index; n = len(h)
    known = {}
    for s in sw: known.setdefault(s[3], []).append(s)
    W = 2 * PV + 1
    lw = np.lib.stride_tricks.sliding_window_view(l, W); hw = np.lib.stride_tricks.sliding_window_view(h, W)
    plo = np.zeros(n, bool); phi = np.zeros(n, bool)
    plo[PV:n - PV] = lw.argmin(1) == PV; phi[PV:n - PV] = hw.argmax(1) == PV
    hist, zones, out = [], [], []
    for t in range(n):
        for s in known.get(t, []):
            hist.append(s)
            if len(hist) >= 7:
                s7 = hist[-7:]; kinds = ''.join(x[0] for x in s7)
                for d, pat in ((1, 'HLHLHLH'), (-1, 'LHLHLHL')):
                    if kinds != pat: continue
                    P = [d * x[1] for x in s7]
                    if P[0] > P[2] > P[4] > P[6] and P[1] > P[3] > P[5]:
                        zones.append(dict(d=d, pts={nm: (x[2], x[1]) for nm, x in zip(NAMES, s7)}, lvl=P[5], start=t,
                                          L=None, H=None, five=None))
        j = t - PV
        for z in zones:
            d = z['d']; lo = d * l[t] if d == 1 else -h[t]; hi = d * h[t] if d == 1 else -l[t]
            if hi >= z['lvl']: z['L'] = z['H'] = z['five'] = None; continue        # above level 3: wait, zone stays
            if j - PV > z['start']:
                isb = plo[j] if d == 1 else phi[j]; ist = phi[j] if d == 1 else plo[j]
                vb = l[j] if d == 1 else -h[j]; vt = h[j] if d == 1 else -l[j]
                if isb and (z['L'] is None or z['H'] is None or vb < z['L'][1]): z['L'] = (j, vb); z['H'] = None; z['five'] = None
                if ist and z['L'] is not None and j > z['L'][0] and vt < z['lvl']: z['H'] = (j, vt); z['five'] = None
            if z['H'] is None: continue
            if z['five'] is None or lo < z['five'][1]: z['five'] = (t, lo)
            if lo < z['L'][1]: z['L'] = (t, lo); z['H'] = z['five'] = None; continue  # lower low: start again
            if hi > z['H'][1] and z['five'][0] > z['H'][0]:
                if ix[t].strftime('%Y-%m') == month:
                    out.append(dict(d=d, pts=z['pts'], lvl=d * z['lvl'], L=(z['L'][0], d * z['L'][1]), H=(z['H'][0], d * z['H'][1]),
                                    five=(z['five'][0], d * z['five'][1]), buy=(t, d * z['H'][1])))
                z['used'] = True
        zones = [z for z in zones if not z.get('used')]
    return out

def draw(df, s, path):
    ix = df.index; i0 = s['pts']['A'][0] - 20; i1 = min(len(df) - 1, s['buy'][0] + 60)
    h, l = df.high.to_numpy()[i0:i1], df.low.to_numpy()[i0:i1]
    W, H_, pad = 1100, 520, 50; n = i1 - i0; ymax, ymin = h.max() + 2, l.min() - 2
    X = lambda i: pad + (i - i0) * (W - 2 * pad) / n; Y = lambda p: pad + (ymax - p) * (H_ - 2 * pad) / (ymax - ymin)
    bars = ''.join(f'<line x1="{X(i0+j):.1f}" y1="{Y(h[j]):.1f}" x2="{X(i0+j):.1f}" y2="{Y(l[j]):.1f}" stroke="#335" stroke-width="1"/>' for j in range(n))
    lab = ''
    for nm, (i, p) in s['pts'].items():
        col = '#c22' if (nm.isalpha()) == (s['d'] == 1) else '#22c'
        dy = -8 if (nm.isalpha()) == (s['d'] == 1) else 18
        lab += f'<text x="{X(i)-5:.1f}" y="{Y(p)+dy:.1f}" font-size="14" font-weight="bold" fill="{col}">{nm}</text>'
    for nm, (i, p), dy, col in (('low', s['L'], 18 if s['d'] == 1 else -8, '#22c'), ('high', s['H'], -8 if s['d'] == 1 else 18, '#c22'),
                                ('higher low' if s['d'] == 1 else 'lower high', s['five'], 18 if s['d'] == 1 else -8, '#22c')):
        lab += f'<text x="{X(i)-10:.1f}" y="{Y(p)+dy:.1f}" font-size="13" font-weight="bold" fill="{col}">{nm}</text>'
    bi, bp = s['buy']
    side = 'BUY' if s['d'] == 1 else 'SELL'
    svg = f'''<svg width="{W}" height="{H_+40}" xmlns="http://www.w3.org/2000/svg" font-family="Arial"><rect width="100%" height="100%" fill="#fff"/>
<text x="20" y="26" font-size="17" font-weight="bold">{side} {ix[bi]:%a %d %b %Y %H:%M} (server time), 1-minute</text>
<line x1="{X(s['pts']['3'][0]):.1f}" y1="{Y(s['lvl']):.1f}" x2="{W-pad}" y2="{Y(s['lvl']):.1f}" stroke="#888" stroke-dasharray="6,4"/>
<text x="{W-pad-90}" y="{Y(s['lvl'])-5:.1f}" font-size="12" fill="#555">level 3 {s['lvl']:.2f}</text>
<line x1="{X(s['H'][0]):.1f}" y1="{Y(bp):.1f}" x2="{X(bi)+40:.1f}" y2="{Y(bp):.1f}" stroke="#0a7" stroke-width="2" stroke-dasharray="5,3"/>
{bars}{lab}<circle cx="{X(bi):.1f}" cy="{Y(bp):.1f}" r="7" fill="#0a7"/>
<text x="{X(bi)+10:.1f}" y="{Y(bp)+(22 if s['d']==1 else -12):.1f}" font-size="14" font-weight="bold" fill="#0a7">{side} {bp:.2f}</text>
<text x="20" y="{H_+30}" font-size="12" fill="#555">{ix[i0]:%d %b %H:%M} to {ix[i1]:%d %b %H:%M}</text></svg>'''
    open(path.replace('.png', '.html'), 'w').write('<html><body style="margin:0">' + svg + '</body></html>')

if __name__ == '__main__':
    month = sys.argv[1] if len(sys.argv) > 1 else '2026-11'
    df = load(); S = find(df, month); ix = df.index
    print(f'{month}: {len(S)} setups ({sum(s["d"] == 1 for s in S)} buys, {sum(s["d"] == -1 for s in S)} sells)')
    for k, s in enumerate(S):
        print(k + 1, 'BUY ' if s['d'] == 1 else 'SELL', 'A', ix[s['pts']['A'][0]].strftime('%d %b %H:%M'), '| level 3', f"{s['lvl']:.2f}",
              '| low', ix[s['L'][0]].strftime('%H:%M'), '| high', ix[s['H'][0]].strftime('%H:%M'), f"{s['H'][1]:.2f}",
              '| entry', ix[s['buy'][0]].strftime('%d %b %H:%M'), '| zone age', f"{(s['buy'][0]-s['pts']['D'][0])/1440:.1f} days")
    if 'draw' in sys.argv:
        N = int(sys.argv[sys.argv.index('draw') + 1])
        for k, s in enumerate(S[:N]): draw(df, s, f'research/owner_examples_23dec/real_{month}_{k+1}.png')
