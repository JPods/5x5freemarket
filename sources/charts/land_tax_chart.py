#!/usr/bin/env python3
"""Draw the land-and-taxes chart from its JSON (readme 126: geometry from the data, text kept separate).

    python3 land_tax_chart.py tulsa-land-tax.json ../../country/projects/images/tulsa-land-tax.svg

Three columns, one row for each kind of place: acres, net tax per acre a year, net tax a year.
Each column has its own linear scale from zero. Net = tax per acre - service cost per acre.
Every figure is drawn dashed when the JSON calls it an estimate.
"""
import json, sys
from xml.sax.saxutils import escape

W, ROW_H, TOP, LEFT = 1400, 92, 120, 240
COLS = [(LEFT, 330), (LEFT + 370, 380), (LEFT + 780, 370)]   # x, width of each column, labels included
LABEL = 100   # room kept for a value's label beyond the longest bar on each side


def money(v, unit=''):
    s = f'${abs(v):,.0f}' if abs(v) < 1e6 else f'${abs(v) / 1e6:,.0f}M'
    return ('−' if v < 0 else '+' if v > 0 else '') + s + unit


def bars(x, w, values, fmt, dashed=False):
    """One column: a zero line, then a bar for each row from zero, on one linear scale."""
    lo, hi = min(0, *values), max(0, *values)
    left = LABEL if lo < 0 else 0
    right = LABEL if hi > 0 else 0
    k = (w - left - right) / (hi - lo)
    zero = x + left + (-lo) * k
    out = [f'<line x1="{zero:.1f}" y1="{TOP - 8}" x2="{zero:.1f}" y2="{TOP + ROW_H * len(values)}" stroke="#555" stroke-width="1.5"/>']
    for i, v in enumerate(values):
        y = TOP + i * ROW_H + 26
        a, b = sorted((zero, zero + v * k))
        dash = ' stroke-dasharray="6 4"' if dashed else ''
        out.append(f'<rect class="bar r{i}" x="{a:.1f}" y="{y}" width="{max(b - a, 1.5):.1f}" height="34"{dash}/>')
        # the label sits outside the bar's end, on the side away from zero
        if v >= 0:
            out.append(f'<text x="{b + 6:.1f}" y="{y + 23}" class="v">{escape(fmt(v))}</text>')
        else:
            out.append(f'<text x="{a - 6:.1f}" y="{y + 23}" class="v" text-anchor="end">{escape(fmt(v))}</text>')
    return out


def main(src, dst):
    d = json.load(open(src))
    rows = d['rows']
    acres = [r['acres'] for r in rows]
    total_acres = sum(acres)
    net_acre = [r['tax_per_acre'] - r['cost_per_acre'] for r in rows]
    net = [a * n for a, n in zip(acres, net_acre)]
    H = TOP + ROW_H * len(rows) + 80
    est = d['kind'] == 'estimate'   # the per-acre taxes and costs; acres are the county's split
    css = ''.join(f'.r{i}{{fill:{r["color"]}}}' for i, r in enumerate(rows))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{escape(d["title"])}">',
         f'<style>text{{font-family:Helvetica,Arial,sans-serif;fill:#222}} .t{{font-size:26px;font-weight:bold}} .h{{font-size:17px;font-weight:bold}} '
         f'.n{{font-size:17px}} .s{{font-size:13px;fill:#666}} .v{{font-size:16px}} .bar{{stroke:#333;stroke-width:1}} {css}</style>',
         '<rect width="100%" height="100%" fill="white"/>',
         f'<text x="20" y="40" class="t">{escape(d["title"])}</text>',
         f'<text x="20" y="66" class="s">{escape(d["source"])}</text>']
    heads = ['Acres', 'Net tax per acre, a year', 'Net tax, a year']
    for (x, w), h in zip(COLS, heads):
        s.append(f'<text x="{x}" y="{TOP - 18}" class="h">{h}</text>')
    for i, r in enumerate(rows):
        y = TOP + i * ROW_H
        s.append(f'<text x="20" y="{y + 42}" class="n">{escape(r["name"])}</text>')
        s.append(f'<text x="20" y="{y + 62}" class="s">Walk Score {r["walk_score"]}</text>')
    s += bars(*COLS[0], acres, lambda v: f'{v:,} ({v / total_acres:.1%})')
    s += bars(*COLS[1], net_acre, money, est)
    s += bars(*COLS[2], net, money, est)
    yb = TOP + ROW_H * len(rows) + 30
    s.append(f'<text x="20" y="{yb}" class="n">All {total_acres:,} acres together: {money(sum(net))} a year.</text>')
    s.append(f'<text x="20" y="{yb + 28}" class="s">{escape(d["note"])}{' Dashed: estimate.' if est else ''}</text>')
    s.append('</svg>')
    open(dst, 'w').write('\n'.join(s) + '\n')
    print(dst, 'acres', total_acres, 'net', [f'{n:,}' for n in net], 'sum', f'{sum(net):,}')


if __name__ == '__main__':
    main(*sys.argv[1:3])
