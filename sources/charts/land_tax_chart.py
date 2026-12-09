#!/usr/bin/env python3
"""Draw the land-and-taxes chart from its JSON (readme 126: geometry from the data, text kept separate).

    python3 land_tax_chart.py tulsa-land-tax.json out.svg

Bill, 2026-12-09: show the share of the land beside the share of the money, as the World Economic Forum
shows walkable places: 1.2% of the land, 19.1% of GDP. Three columns, each 100%: the land, the taxes it
pays, what it costs to serve. A band joins each kind of place from column to column, so a sliver of land
that pays a quarter of the taxes widens before the eye. The national figure stands beside it. The volume
of the loss, acres x net per acre, is written underneath. Columns of estimates are dashed.
"""
import json, sys
from xml.sax.saxutils import escape

W, H = 1200, 740
TOP, COL_H, COL_W = 150, 400, 120
COL_X = [150, 450, 750]
CMP_X = 1000   # the national comparison


def money(v):
    s = f'${abs(v):,.0f}' if abs(v) < 1e6 else f'${abs(v) / 1e6:,.0f} million'
    return ('−' if v < 0 else '+' if v > 0 else '') + s


def stack(values):
    """Top and bottom y of each share in a 100% column, the first share at the top."""
    tot, y, out = sum(values), TOP, []
    for v in values:
        h = COL_H * v / tot
        out.append((y, y + h))
        y += h
    return out


def labels(spans, x, texts, cls):
    """Labels right of a column at each share's middle, pushed down so none overlap."""
    out, last = [], -1e9
    for (a, b), t in zip(spans, texts):
        y = max((a + b) / 2 + 6, last + 20)
        last = y
        out.append(f'<text x="{x}" y="{y:.1f}" class="{cls}">{escape(t)}</text>')
    return out


def main(src, dst):
    d = json.load(open(src))
    rows = d['rows']
    acres = [r['acres'] for r in rows]
    tax = [r['acres'] * r['tax_per_acre'] for r in rows]
    cost = [r['acres'] * r['cost_per_acre'] for r in rows]
    net = [t - c for t, c in zip(tax, cost)]
    cols = [('The land', acres, False), ('Taxes it pays', tax, d['kind'] == 'estimate'), ('Cost to serve it', cost, d['kind'] == 'estimate')]
    spans = [stack(v) for _, v, _ in cols]
    css = ''.join(f'.r{i}{{fill:{r["color"]}}}' for i, r in enumerate(rows))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{escape(d["title"])}">',
         f'<style>text{{font-family:Helvetica,Arial,sans-serif;fill:#222}} .t{{font-size:26px;font-weight:bold}} .h{{font-size:18px;font-weight:bold}} '
         f'.n{{font-size:16px}} .s{{font-size:13px;fill:#555}} .p{{font-size:17px;font-weight:bold}} .neg{{fill:#b2182b}} .pos{{fill:#1a7a40}} '
         f'.band{{opacity:.28}} .seg{{stroke:#333;stroke-width:.8}} {css}</style>',
         '<rect width="100%" height="100%" fill="white"/>',
         f'<text x="20" y="40" class="t">{escape(d["title"])}</text>',
         f'<text x="20" y="64" class="s">{escape(d["source"])}</text>']
    # legend
    for i, r in enumerate(rows):
        x = 20 + i * 300
        s.append(f'<rect class="r{i}" x="{x}" y="88" width="16" height="16"/><text x="{x + 24}" y="101" class="n">{escape(r["name"])} (Walk Score {r["walk_score"]})</text>')
    # bands between columns, under the columns
    for c in range(len(cols) - 1):
        x0, x1 = COL_X[c] + COL_W, COL_X[c + 1]
        for i in range(len(rows)):
            (a0, b0), (a1, b1) = spans[c][i], spans[c + 1][i]
            m = (x0 + x1) / 2
            s.append(f'<path class="band r{i}" d="M{x0},{a0:.1f} C{m},{a0:.1f} {m},{a1:.1f} {x1},{a1:.1f} L{x1},{b1:.1f} C{m},{b1:.1f} {m},{b0:.1f} {x0},{b0:.1f} Z"/>')
    # the columns
    for c, (head, vals, est) in enumerate(cols):
        x = COL_X[c]
        dash = ' stroke-dasharray="5 3"' if est else ''
        s.append(f'<text x="{x + COL_W / 2}" y="{TOP - 14}" class="h" text-anchor="middle">{head}</text>')
        tot = sum(vals)
        for i, (a, b) in enumerate(spans[c]):
            s.append(f'<rect class="seg r{i}" x="{x}" y="{a:.1f}" width="{COL_W}" height="{max(b - a, 1):.1f}"{dash}/>')
        s += labels(spans[c], x + COL_W + 8, [f'{v / tot:.1%}' for v in vals], 'p')
        unit = 'acres' if c == 0 else 'a year'
        tt = f'{tot:,} acres' if c == 0 else f'{money(tot)[1:]} a year'
        s.append(f'<text x="{x + COL_W / 2}" y="{TOP + COL_H + 22}" class="s" text-anchor="middle">{escape(tt)}</text>')
    # the national comparison: two columns, walkable share only
    cmp = d.get('compare')
    if cmp:
        g = rows[0]['color']
        s.append(f'<text x="{CMP_X + 85}" y="{TOP - 14}" class="h" text-anchor="middle">Walkable places</text>')
        s.append(f'<text x="{CMP_X + 85}" y="{TOP + 4}" class="s" text-anchor="middle">35 largest US metros</text>')
        for j, (head, pct) in enumerate((('Land', cmp['land_pct']), ('GDP', cmp['gdp_pct']))):
            x = CMP_X + j * 100
            h = COL_H * pct / 100
            s.append(f'<rect x="{x}" y="{TOP + 20}" width="70" height="{COL_H - 20}" fill="#eee" stroke="#999" stroke-width=".8"/>')
            s.append(f'<rect x="{x}" y="{TOP + 20}" width="70" height="{max(h * (COL_H - 20) / COL_H, 1):.1f}" fill="{g}" stroke="#333" stroke-width=".8"/>')
            s.append(f'<text x="{x + 35}" y="{TOP + 20 + h * (COL_H - 20) / COL_H + 20:.1f}" class="p" text-anchor="middle">{pct}%</text>')
            s.append(f'<text x="{x + 35}" y="{TOP + COL_H + 22}" class="s" text-anchor="middle">{head}</text>')
    # the volume of the loss
    y = TOP + COL_H + 62
    s.append(f'<text x="20" y="{y}" class="h">Net, a year: tax paid less cost to serve</text>')
    for i, r in enumerate(rows):
        x = 20 + i * 330
        cls = 'neg' if net[i] < 0 else 'pos'
        s.append(f'<text x="{x}" y="{y + 30}" class="n">{escape(r["name"])}: <tspan class="p {cls}">{escape(money(net[i]))}</tspan></text>')
        s.append(f'<text x="{x}" y="{y + 50}" class="s">{acres[i]:,} acres × {escape(money(net[i] // acres[i]))} an acre</text>')
    s.append(f'<text x="1000" y="{y + 30}" class="n">All: <tspan class="p neg">{escape(money(sum(net)))}</tspan></text>')
    s.append(f'<text x="20" y="{H - 34}" class="s">{escape(d["note"])} Dashed: estimate.</text>')
    if cmp:
        s.append(f'<text x="20" y="{H - 14}" class="s">Walkable places in the 35 largest metros, measured: {escape(cmp["source"])}.</text>')
    s.append('</svg>')
    open(dst, 'w').write('\n'.join(s) + '\n')
    for (head, v, _) in cols:
        print(head, [f'{x / sum(v):.1%}' for x in v], f'{sum(v):,}')
    print('net', [f'{n:,}' for n in net], 'sum', f'{sum(net):,}')


if __name__ == '__main__':
    main(*sys.argv[1:3])
