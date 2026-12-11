#!/usr/bin/env python3
"""Draw the land pie with the money grafted out to the right (readme 126: geometry from the data).

    python3 land_pie_chart.py tulsa-land-tax.json out.svg

Bill, 2026-12-09: "a right facing PacMan sideway facing pie chart of walkable, recreational, car-centric,
undeveloped, with the income/losses grafted out to the right." The pie is the land, 360 degrees = all the
acres. The walkable slices sit at three o'clock, pulled out of the pie so it opens like a mouth facing
right. From each slice a leader runs to its bar: taxes less cost to serve, a year, from one zero line,
with acres x net per acre under it. Estimates are dashed.
"""
import json, math, sys
from xml.sax.saxutils import escape

W, H = 1200, 860
CX, CY, R = 150, 290, 93    # R cut 30% twice to print on one page (Bill 12-09)
PULL = 20                       # how far the walkable slices stand out of the pie
LEAD_X = 330                    # where the leaders meet the rows
ZERO_X, NEG_W, POS_W = 965, 225, 150


def money(v, short=False):
    m = abs(v) / 1e6
    s = (f'${m:,.0f}M' if short else f'${m:,.0f} million') if abs(v) >= 1e6 else f'${abs(v):,.0f}'
    if short and 0 < abs(v) < 1e6:
        s = f'${abs(v) / 1e6:.1f}M'
    return ('−' if v < 0 else '+' if v > 0 else '') + s


def pt(a, r, dx=0, dy=0):
    return CX + dx + r * math.cos(a), CY + dy + r * math.sin(a)


def main(src, dst):
    d = json.load(open(src))
    rows = d['rows']
    acres = [r['acres'] for r in rows]
    tot = sum(acres)
    net = [r['acres'] * (r['tax_per_acre'] - r['cost_per_acre']) for r in rows]
    tax = [r['acres'] * r['tax_per_acre'] for r in rows]
    md = d.get('maintenance_deficit')          # deferred maintenance, below the land rows (Bill 12-10, Q119)
    md_net = -md['vehicles'] * md['per_motorist'] if md else 0
    total = sum(net) + md_net
    fc = d.get('forecast')                     # JPods forecasts, dotted (Bill 12-10: "yes", forecast rows on the county chart)
    fcs = []
    if fc:
        lanes = round(fc['road_miles'] * fc['lanes_per_road_mile'] * fc['shift'] * fc['lane_cut'])
        cut = (md['vehicles'] if md else 0) * fc['miles_per_vehicle'] * fc['shift']
        pod = cut * fc['pod_share']
        fcs = [('Forecast: maintenance avoided', lanes * fc['per_lane_mile'],
                f'{lanes:,} lane miles retired × ${fc["per_lane_mile"]:,}'),
               (f"Forecast: local {fc['local_share']:.0%} of pod fares", pod * fc['fare_per_mile'] * fc['local_share'],
                f'{pod / 1e9:.2f}B pod-miles × ${fc["fare_per_mile"]:.2f}')]
    after = total + sum(v for _, v, _ in fcs)
    scale = min(NEG_W / max(-min(net + [total, after]), 1), POS_W / max(max(net + [v for _, v, _ in fcs]), 1))
    css = ''.join(f'.r{i}{{fill:{r["color"]}}}' for i, r in enumerate(rows))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{escape(d["title"])}">',
         '<style>text{font-family:Helvetica,Arial,sans-serif;fill:#222} .t{font-size:25px;font-weight:bold} '
         '.h{font-size:16px;font-weight:bold} .n{font-size:16px;font-weight:bold} .s{font-size:13px;fill:#555} '
         '.p{font-size:15px;font-weight:bold} .neg{fill:#b2182b} .pos{fill:#1a7a40} .w{fill:#fff} '
         f'.seg{{stroke:#fff;stroke-width:1.5}} .lead{{stroke:#666;stroke-width:1;fill:none}} {css}</style>',
         '<rect width="100%" height="100%" fill="white"/>']

    # slices: the first row centred on three o'clock, the rest following clockwise
    a0 = -math.pi * acres[0] / tot
    spans, a = [], a0
    for v in acres:
        b = a + 2 * math.pi * v / tot
        spans.append((a, b))
        a = b
    walk = [i for i, r in enumerate(rows) if r['name'].startswith('Walkable')]
    anchors = []
    for i, (a, b) in enumerate(spans):
        m = (a + b) / 2
        dx, dy = (PULL * math.cos(0), PULL * math.sin(0)) if i in walk else (0, 0)
        x0, y0 = pt(a, R, dx, dy)
        x1, y1 = pt(b, R, dx, dy)
        big = 1 if b - a > math.pi else 0
        s.append(f'<path class="seg r{i}" d="M{CX + dx:.1f},{CY + dy:.1f} L{x0:.1f},{y0:.1f} A{R},{R} 0 {big} 1 {x1:.1f},{y1:.1f} Z"/>')
        # the leader leaves from the slice's rim nearest the right-hand side
        half = min(0.5, (b - a) / 2)
        la = m if i in walk else (a + half if 0 < a < math.pi else b - half)
        anchors.append(pt(la, R + 4, dx, dy))
    # rows on the right, ordered top to bottom by where their leaders leave the pie
    order = sorted(range(len(rows)), key=lambda i: anchors[i][1])
    top = 130
    gap = 78
    s.append(f'<text x="{ZERO_X}" y="{top - 52}" class="h" text-anchor="middle">Taxes less cost to serve, a year</text>')
    s.append(f'<text x="{ZERO_X - 10}" y="{top - 32}" class="s" text-anchor="end">◀ loss</text>')
    s.append(f'<text x="{ZERO_X + 10}" y="{top - 32}" class="s">gain ▶</text>')
    s.append(f'<text x="{CX}" y="{CY - R - 18}" class="h" text-anchor="middle">The land: {tot:,} acres</text>')
    s.insert(3, f'<text x="20" y="40" class="t">{escape(d["title"])}</text>')
    s.insert(4, f'<text x="20" y="64" class="s">{escape(d["source"])}</text>')
    for k, i in enumerate(order):
        r, y = rows[i], top + k * gap
        est = ' stroke-dasharray="5 3"' if (r.get('kind') or d['kind']) == 'estimate' else ''
        ax, ay = anchors[i]
        s.append(f'<path class="lead" d="M{ax:.1f},{ay:.1f} C{ax + 60:.1f},{ay:.1f} {LEAD_X - 60},{y + 13} {LEAD_X},{y + 13}"/>')
        s.append(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="2.5" fill="#666"/>')
        pct = 100 * acres[i] / tot
        s.append(f'<text x="{LEAD_X + 6}" y="{y + 9}" class="n">{escape(r["name"])}</text>')
        s.append(f'<text x="{LEAD_X + 6}" y="{y + 28}" class="s">{pct:.1f}% of the land</text>')
        s.append(f'<text x="{LEAD_X + 6}" y="{y + 45}" class="s">{100 * tax[i] / sum(tax):.1f}% of the taxes</text>')
        w = abs(net[i]) * scale
        x = ZERO_X - w if net[i] < 0 else ZERO_X
        fill = '#d73027' if net[i] < 0 else '#1a9850'
        s.append(f'<rect x="{x:.1f}" y="{y}" width="{max(w, 1.5):.1f}" height="26" fill="{fill}" stroke="#333" stroke-width=".8"{est}/>')
        lab, cls = escape(money(net[i], short=True)), 'neg' if net[i] < 0 else 'pos'
        if w > 90:
            s.append(f'<text x="{x + w / 2:.1f}" y="{y + 19}" class="p w" text-anchor="middle">{lab}</text>')
        elif net[i] < 0:
            s.append(f'<text x="{x - 8:.1f}" y="{y + 19}" class="p {cls}" text-anchor="end">{lab}</text>')
        else:
            s.append(f'<text x="{x + w + 8:.1f}" y="{y + 19}" class="p {cls}">{lab}</text>')
        s.append(f'<text x="{ZERO_X - NEG_W}" y="{y + 45}" class="s">{acres[i]:,} acres × {escape(money(net[i] // acres[i]))} an acre</text>')
    y = top + len(rows) * gap
    if md:
        s.append(f'<line x1="{LEAD_X}" y1="{y - 18}" x2="{W - 20}" y2="{y - 18}" stroke="#999"/>')
        s.append(f'<text x="{LEAD_X + 6}" y="{y + 9}" class="n">{escape(md["name"])}</text>')
        s.append(f'<text x="{LEAD_X + 6}" y="{y + 28}" class="s">roads in need of repair: ASCE Oklahoma 2026</text>')
        w = abs(md_net) * scale
        s.append(f'<rect x="{ZERO_X - w:.1f}" y="{y}" width="{w:.1f}" height="26" fill="#d73027" stroke="#333" stroke-width=".8" stroke-dasharray="5 3"/>')
        s.append(f'<text x="{ZERO_X - w / 2:.1f}" y="{y + 19}" class="p w" text-anchor="middle">{escape(money(md_net, short=True))}</text>')
        s.append(f'<text x="{ZERO_X - NEG_W}" y="{y + 45}" class="s">{md["vehicles"]:,} vehicles × ${md["per_motorist"]:,} a motorist</text>')
        y += gap
    s.append(f'<line x1="{LEAD_X}" y1="{y - 18}" x2="{W - 20}" y2="{y - 18}" stroke="#999"/>')
    s.append(f'<text x="{LEAD_X + 6}" y="{y + 19}" class="n">All of {escape(d["place_name"])}{": land + deferred" if md else ""}</text>')
    w = abs(total) * scale
    s.append(f'<rect x="{ZERO_X - w:.1f}" y="{y}" width="{w:.1f}" height="26" fill="#d73027" stroke="#333" stroke-width=".8" stroke-dasharray="5 3"/>')
    s.append(f'<text x="{ZERO_X - w / 2:.1f}" y="{y + 19}" class="p w" text-anchor="middle">{escape(money(total, short=True))}</text>')
    if fcs:
        sg = 58
        y += sg
        for name, v, sub in fcs:
            w = abs(v) * scale
            s.append(f'<text x="{LEAD_X + 6}" y="{y + 9}" class="n">{escape(name)}</text>')
            s.append(f'<text x="{LEAD_X + 6}" y="{y + 28}" class="s">{escape(sub)}</text>')
            s.append(f'<rect x="{ZERO_X:.1f}" y="{y}" width="{w:.1f}" height="26" fill="#1a9850" fill-opacity=".55" stroke="#333" stroke-width="1.2" stroke-dasharray="1.5 2.5"/>')
            s.append(f'<text x="{ZERO_X + w + 8:.1f}" y="{y + 19}" class="p pos">{escape(money(v, short=True))}</text>')
            y += sg
        s.append(f'<line x1="{LEAD_X}" y1="{y - 18}" x2="{W - 20}" y2="{y - 18}" stroke="#999"/>')
        s.append(f'<text x="{LEAD_X + 6}" y="{y + 19}" class="n">After JPods (forecast)</text>')
        w = abs(after) * scale
        s.append(f'<rect x="{ZERO_X - w:.1f}" y="{y}" width="{w:.1f}" height="26" fill="#d73027" stroke="#333" stroke-width="1.2" stroke-dasharray="1.5 2.5"/>')
        s.append(f'<text x="{ZERO_X - w / 2:.1f}" y="{y + 19}" class="p w" text-anchor="middle">{escape(money(after, short=True))}</text>')
    s.append(f'<line x1="{ZERO_X}" y1="{top - 22}" x2="{ZERO_X}" y2="{y + 34}" stroke="#333" stroke-width="1.2"/>')
    if d.get('layers'):
        s.append(f'<text x="20" y="{H - 74}" class="s">{escape(d["layers"])}</text>')
    s.append(f'<text x="20" y="{H - 54}" class="s">{escape(d["note"])}</text>')
    s.append(f'<text x="20" y="{H - 34}" class="s">{"Dotted: JPods forecast. " if fcs else ""}Dashed: estimate. The walkable slices are drawn true to size and pulled out of the pie.</text>')
    cmp = d.get('compare')
    if cmp:
        s.append(f'<text x="20" y="{H - 14}" class="s">Nationally, walkable places are {cmp["land_pct"]}% of the land of the 35 largest US metros and make {cmp["gdp_pct"]}% of GDP, measured: Foot Traffic Ahead 2023; World Economic Forum.</text>')
    s.append('</svg>')
    open(dst, 'w').write('\n'.join(s) + '\n')
    for i, r in enumerate(rows):
        print(f'{r["name"]:22} {acres[i]:>8,} {100 * acres[i] / tot:5.1f}%  net {net[i]:>14,}')
    print('land', f'{sum(net):,}', 'deferred', f'{md_net:,}', 'all', f'{total:,}', 'acres', f'{tot:,}')
    for name, v, sub in fcs:
        print(name, f'{v:,.0f}', sub)
    print('after', f'{after:,.0f}')


if __name__ == '__main__':
    main(*sys.argv[1:3])
