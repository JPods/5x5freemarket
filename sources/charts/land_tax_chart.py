#!/usr/bin/env python3
"""Draw the land-and-taxes chart from its JSON (readme 126: geometry from the data, text kept separate).

    python3 land_tax_chart.py tulsa-land-tax.json out.svg

Bill, 2026-12-09: show the share of the land beside the share of the money, as the World Economic Forum
shows walkable places: 1.2% of the land, 19.1% of GDP; and show the volume of the loss. The three-column
ribbon version was still confusing (Bill, same day), so each kind of place is now one row read left to
right: its share of the land, its share of the taxes, and its net a year drawn from a zero line, with
acres x net per acre written under it. The national figure is a last row in the same form. The title
states the finding. Bars of estimates are dashed.
"""
import json, sys
from xml.sax.saxutils import escape

W = 1200
NAME_X = 20
SHARE_X, SHARE_W = [300, 540], 200          # share of land, share of taxes: 0..100%
ZERO_X, NET_LEFT, NET_RIGHT = 1000, 790, 1110   # net a year: losses run left, gains right
ROW_H, TOP = 78, 170


def money(v, short=False):
    m = abs(v) / 1e6
    s = (f'${m:,.0f}M' if short else f'${m:,.0f} million') if abs(v) >= 1e6 else f'${abs(v):,.0f}'
    return ('−' if v < 0 else '+' if v > 0 else '') + s


def share_bar(x, y, pct, color, dash, label):
    w = max(SHARE_W * pct / 100, 1.5)
    return [f'<rect x="{x}" y="{y}" width="{SHARE_W}" height="26" fill="#f0f0f0" stroke="#bbb" stroke-width=".8"/>',
            f'<rect x="{x}" y="{y}" width="{w:.1f}" height="26" fill="{color}" stroke="#333" stroke-width=".8"{dash}/>',
            f'<text x="{x + w - 8:.1f}" y="{y + 19}" class="p w" text-anchor="end">{escape(label)}</text>' if pct > 70 else
            f'<text x="{x + w + 8:.1f}" y="{y + 19}" class="p">{escape(label)}</text>']


def main(src, dst):
    d = json.load(open(src))
    rows = d['rows']
    acres = [r['acres'] for r in rows]
    tax = [r['acres'] * r['tax_per_acre'] for r in rows]
    net = [r['acres'] * (r['tax_per_acre'] - r['cost_per_acre']) for r in rows]
    land_pct = [100 * a / sum(acres) for a in acres]
    tax_pct = [100 * t / sum(tax) for t in tax]
    scale = min((ZERO_X - NET_LEFT) / max(-min(net), 1), (NET_RIGHT - ZERO_X) / max(max(net), 1))
    est = ' stroke-dasharray="5 3"' if d['kind'] == 'estimate' else ''
    cmp = d.get('compare')
    H = TOP + ROW_H * (len(rows) + 1) + (ROW_H if cmp else 0) + 60

    # the finding, from the data: the walkable sliver and the car-centric bulk
    best, worst = max(range(len(rows)), key=lambda i: net[i]), min(range(len(rows)), key=lambda i: net[i])
    title = (f'{d["place_name"]}: {land_pct[best]:.1f}% of the land pays {tax_pct[best]:.0f}% of the taxes. '
             f'The other {land_pct[worst]:.0f}% loses {money(-net[worst])[1:]} a year.')

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{escape(title)}">',
         '<style>text{font-family:Helvetica,Arial,sans-serif;fill:#222} .t{font-size:25px;font-weight:bold} '
         '.h{font-size:16px;font-weight:bold} .n{font-size:17px;font-weight:bold} .s{font-size:13px;fill:#555} '
         '.p{font-size:16px;font-weight:bold} .neg{fill:#b2182b} .pos{fill:#1a7a40} .w{fill:#fff}</style>',
         '<rect width="100%" height="100%" fill="white"/>',
         f'<text x="{NAME_X}" y="42" class="t">{escape(title)}</text>',
         f'<text x="{NAME_X}" y="68" class="s">{escape(d["source"])}</text>']

    # column heads
    heads = [(SHARE_X[0], 'Share of the land', 'start'), (SHARE_X[1], 'Share of the taxes', 'start'),
             (ZERO_X, 'Taxes less cost to serve, a year', 'middle')]
    for x, h, a in heads:
        s.append(f'<text x="{x}" y="{TOP - 40}" class="h" text-anchor="{a}">{h}</text>')
    s.append(f'<text x="{ZERO_X - 10}" y="{TOP - 20}" class="s" text-anchor="end">◀ loss</text>')
    s.append(f'<text x="{ZERO_X + 10}" y="{TOP - 20}" class="s">gain ▶</text>')

    def net_bar(y, v, sub):
        w = abs(v) * scale
        x = ZERO_X - w if v < 0 else ZERO_X
        cls = 'neg' if v < 0 else 'pos'
        out = [f'<rect x="{x:.1f}" y="{y}" width="{max(w, 1.5):.1f}" height="26" fill="{"#d73027" if v < 0 else "#1a9850"}" stroke="#333" stroke-width=".8"{est}/>']
        lab = escape(money(v, short=True))
        if w > 90:   # inside a long bar, in white
            out.append(f'<text x="{x + w / 2:.1f}" y="{y + 19}" class="p w" text-anchor="middle">{lab}</text>')
        elif v < 0:
            out.append(f'<text x="{x - 8:.1f}" y="{y + 19}" class="p {cls}" text-anchor="end">{lab}</text>')
        else:
            out.append(f'<text x="{x + w + 8:.1f}" y="{y + 19}" class="p {cls}">{lab}</text>')
        if sub:
            out.append(f'<text x="{NET_LEFT}" y="{y + 44}" class="s">{escape(sub)}</text>')
        return out

    y = TOP
    for i, r in enumerate(rows):
        s.append(f'<rect x="{NAME_X}" y="{y + 5}" width="16" height="16" fill="{r["color"]}"/>')
        s.append(f'<text x="{NAME_X + 24}" y="{y + 19}" class="n">{escape(r["name"])}</text>')
        s.append(f'<text x="{NAME_X + 24}" y="{y + 40}" class="s">{f'Walk Score {r["walk_score"]} · ' if r.get('walk_score') else ''}{acres[i]:,} acres</text>')
        s += share_bar(SHARE_X[0], y, land_pct[i], r['color'], '', f'{land_pct[i]:.1f}%')
        s += share_bar(SHARE_X[1], y, tax_pct[i], r['color'], est, f'{tax_pct[i]:.1f}%')
        s += net_bar(y, net[i], f'{acres[i]:,} acres × {money(net[i] // acres[i])} an acre')
        y += ROW_H
    # the whole county
    s.append(f'<line x1="{NAME_X}" y1="{y - 12}" x2="{W - 20}" y2="{y - 12}" stroke="#999"/>')
    s.append(f'<text x="{NAME_X}" y="{y + 19}" class="n">All of {escape(d["place_name"])}</text>')
    s.append(f'<text x="{NAME_X}" y="{y + 40}" class="s">{sum(acres):,} acres · {money(sum(tax))[1:]} in taxes a year</text>')
    s += net_bar(y, sum(net), '')
    s.append(f'<line x1="{ZERO_X}" y1="{TOP - 8}" x2="{ZERO_X}" y2="{y + 34}" stroke="#333" stroke-width="1.2"/>')
    y += ROW_H
    # the nation, same form, measured
    if cmp:
        g = rows[0]['color']
        s.append(f'<line x1="{NAME_X}" y1="{y - 12}" x2="{W - 20}" y2="{y - 12}" stroke="#999"/>')
        s.append(f'<text x="{NAME_X}" y="{y + 19}" class="n">Walkable places, US</text>')
        s.append(f'<text x="{NAME_X}" y="{y + 40}" class="s">35 largest metros, measured</text>')
        s += share_bar(SHARE_X[0], y, cmp['land_pct'], g, '', f'{cmp["land_pct"]}%')
        s += share_bar(SHARE_X[1], y, cmp['gdp_pct'], g, '', f'{cmp["gdp_pct"]}% of GDP')
        y += ROW_H
    s.append(f'<text x="{NAME_X}" y="{y + 4}" class="s">{escape(d["note"])} Dashed: estimate.</text>')
    if cmp:
        s.append(f'<text x="{NAME_X}" y="{y + 24}" class="s">Walkable places, measured: {escape(cmp["source"])}.</text>')
    s.append('</svg>')
    open(dst, 'w').write('\n'.join(s) + '\n')
    print(title)
    print('land', [f'{p:.1f}' for p in land_pct], 'tax', [f'{p:.1f}' for p in tax_pct], f'{sum(tax):,}')
    print('net', [f'{n:,}' for n in net], 'sum', f'{sum(net):,}', 'H', H)


if __name__ == '__main__':
    main(*sys.argv[1:3])
