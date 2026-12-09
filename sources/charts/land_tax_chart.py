#!/usr/bin/env python3
"""Draw the land-and-taxes chart from its JSON (readme 126: geometry from the data, text kept separate).

    python3 land_tax_chart.py tulsa-land-tax.json ../../country/projects/images/tulsa-land-tax.svg

Bill, 2026-12-09: "The pie chart is shocking." The left is a pie of the acres: nearly all the land is
car-centric. The right is the net tax each kind of place pays a year, one bar from zero on one linear
scale, with acres x net per acre written under it: a small loss on each acre, times the acres, is the
volume of the loss. Net = tax per acre - service cost per acre. Tax bars are dashed when estimates.
"""
import json, math, sys
from xml.sax.saxutils import escape

W, H = 1200, 660
PIE_X, PIE_Y, R = 210, 290, 160
BAR_X0, BAR_X1, BAR_TOP, BAR_BOT = 560, 1170, 130, 500   # the bar panel; the zero line falls where the data put it


def money(v):
    s = f'${abs(v):,.0f}' if abs(v) < 1e6 else f'${abs(v) / 1e6:,.0f} million'
    return ('−' if v < 0 else '+' if v > 0 else '') + s


def main(src, dst):
    d = json.load(open(src))
    rows = d['rows']
    acres = [r['acres'] for r in rows]
    total = sum(acres)
    per = [r['tax_per_acre'] - r['cost_per_acre'] for r in rows]
    net = [a * p for a, p in zip(acres, per)]
    est = d['kind'] == 'estimate'
    css = ''.join(f'.r{i}{{fill:{r["color"]}}}' for i, r in enumerate(rows))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{escape(d["title"])}">',
         f'<style>text{{font-family:Helvetica,Arial,sans-serif;fill:#222}} .t{{font-size:26px;font-weight:bold}} .h{{font-size:20px;font-weight:bold}} '
         f'.n{{font-size:16px}} .s{{font-size:13px;fill:#555}} .big{{font-size:19px;font-weight:bold}} .neg{{fill:#b2182b}} .pos{{fill:#1a7a40}} '
         f'.seg{{stroke:white;stroke-width:1.5}} .bar{{stroke:#333;stroke-width:1}} {css}</style>',
         '<rect width="100%" height="100%" fill="white"/>',
         f'<text x="20" y="40" class="t">{escape(d["title"])}</text>',
         f'<text x="20" y="64" class="s">{escape(d["source"])}</text>',
         f'<text x="{PIE_X}" y="{PIE_Y - R - 22}" class="h" text-anchor="middle">Acres</text>']

    # ---- pie of the acres, from twelve o'clock, clockwise
    a0 = -math.pi / 2
    for i, a in enumerate(acres):
        a1 = a0 + 2 * math.pi * a / total
        x0, y0 = PIE_X + R * math.cos(a0), PIE_Y + R * math.sin(a0)
        x1, y1 = PIE_X + R * math.cos(a1), PIE_Y + R * math.sin(a1)
        big = 1 if a1 - a0 > math.pi else 0
        s.append(f'<path class="seg r{i}" d="M{PIE_X},{PIE_Y} L{x0:.1f},{y0:.1f} A{R},{R} 0 {big} 1 {x1:.1f},{y1:.1f} Z"/>')
        a0 = a1
    # legend under the pie
    for i, r in enumerate(rows):
        y = PIE_Y + R + 30 + i * 24
        s.append(f'<rect class="r{i}" x="{PIE_X - R}" y="{y - 13}" width="16" height="16"/>')
        s.append(f'<text x="{PIE_X - R + 24}" y="{y}" class="n">{escape(r["name"])}: {acres[i]:,} acres, {acres[i] / total:.1%}</text>')

    # ---- net tax a year: one linear scale from zero
    lo, hi = min(0, *net), max(0, *net)
    k = (BAR_BOT - BAR_TOP) / (hi - lo)
    zero = BAR_TOP + hi * k
    s.append(f'<text x="{(BAR_X0 + BAR_X1) / 2}" y="{BAR_TOP - 38}" class="h" text-anchor="middle">Net tax, a year</text>')
    s.append(f'<line x1="{BAR_X0}" y1="{zero:.1f}" x2="{BAR_X1}" y2="{zero:.1f}" stroke="#555" stroke-width="1.5"/>')
    s.append(f'<text x="{BAR_X0 - 6}" y="{zero + 5:.1f}" class="s" text-anchor="end">$0</text>')
    slot = (BAR_X1 - BAR_X0) / len(rows)
    bw = slot * 0.5
    dash = ' stroke-dasharray="6 4"' if est else ''
    for i, (r, v) in enumerate(zip(rows, net)):
        cx = BAR_X0 + slot * (i + 0.5)
        y0, y1 = sorted((zero, zero - v * k))
        s.append(f'<rect class="bar r{i}" x="{cx - bw / 2:.1f}" y="{y0:.1f}" width="{bw:.1f}" height="{max(y1 - y0, 1.5):.1f}"{dash}/>')
        cls = 'neg' if v < 0 else 'pos'
        ly = y1 + 24 if v < 0 else y0 - 10   # the value sits beyond the bar's end
        s.append(f'<text x="{cx:.1f}" y="{ly:.1f}" class="big {cls}" text-anchor="middle">{escape(money(v))}</text>')
        # name and the multiplication that makes the volume, above the bar when it goes down, below when it goes up
        ny = zero - 46 if v < 0 else zero + 22
        s.append(f'<text x="{cx:.1f}" y="{ny:.1f}" class="n" text-anchor="middle">{escape(r["name"])}</text>')
        s.append(f'<text x="{cx:.1f}" y="{ny + 18:.1f}" class="s" text-anchor="middle">{acres[i]:,} acres × {escape(money(per[i]))}</text>')

    yb = H - 40
    s.append(f'<text x="20" y="{yb}" class="n">All {total:,} acres together: <tspan class="big neg">{escape(money(sum(net)))} a year</tspan>. '
             f'A small loss on each acre, times the acres, is the volume of the loss.</text>')
    s.append(f'<text x="20" y="{yb + 24}" class="s">{escape(d["note"])}{" Dashed: estimate." if est else ""}</text>')
    s.append('</svg>')
    open(dst, 'w').write('\n'.join(s) + '\n')
    print(dst, 'acres', total, 'net', [f'{n:,}' for n in net], 'sum', f'{sum(net):,}')


if __name__ == '__main__':
    main(*sys.argv[1:3])
