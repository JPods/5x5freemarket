#!/usr/bin/env python3
"""Fill the sources database (known.json) with World Bank figures for every country.

Run by hand when the figures should be refreshed: python3 sources/fetch_world.py
The World Bank API gives the browser no CORS, so the page cannot ask it; this script asks it once and the
build puts the answers on the page (Bill, 2026-12-08: "start building a database of sources for all the
question values"). Each figure keeps its year and the indicator it came from. Figures from other sources
(a returned form, a lookup) are never touched: this script replaces only its own entries.
Python standard library only.
"""
import datetime, json, os, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, 'known.json')
API = 'https://api.worldbank.org/v2/'
BY = 'world-bank'
SITE = 'https://data.worldbank.org/indicator/'

# The indicators, by World Bank code.
IND = {
    'pop': 'SP.POP.TOTL',          # population
    'merch': 'TX.VAL.MRCH.CD.WT',  # merchandise exports, current US$
    'food': 'TX.VAL.FOOD.ZS.UN',   # food, % of merchandise exports
    'agri': 'TX.VAL.AGRI.ZS.UN',   # agricultural raw materials, % of merchandise exports
    'fuel': 'TX.VAL.FUEL.ZS.UN',   # fuel, % of merchandise exports
    'ores': 'TX.VAL.MMTL.ZS.UN',   # ores and metals, % of merchandise exports
    'exp': 'NE.EXP.GNFS.CD',       # exports of goods and services, current US$
    'elec': 'EG.ELC.ACCS.ZS',      # access to electricity, % of population
    'water': 'SH.H2O.SMDW.ZS',     # safely managed drinking water, % of population
    'sani': 'SH.STA.SMSS.ZS',      # safely managed sanitation, % of population
    'traffic': 'SH.STA.TRAF.P5',   # road traffic deaths per 100,000 people
    'fx': 'PA.NUS.FCRF',           # official exchange rate, local currency per US$
}


def get(path):
    with urllib.request.urlopen(API + path, timeout=60) as r:
        return json.load(r)


def latest(code):
    """{ISO2: (value, year)}: the most recent year that has a value."""
    rows = get(f'country/all/indicator/{code}?format=json&mrnev=1&per_page=400')[1] or []
    return {r['country']['id']: (r['value'], r['date']) for r in rows if r['value'] is not None}


def main():
    countries = {c['iso2Code']: c['name'] for c in get('country?format=json&per_page=400')[1]
                 if c['region']['value'] != 'Aggregates'}
    data = {k: latest(code) for k, code in IND.items()}
    print(f'{len(countries)} countries; ' + ', '.join(f'{k} {len(v)}' for k, v in data.items()))
    db = json.load(open(DB)) if os.path.exists(DB) else {'version': 1, 'places': {}}
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    million = lambda usd: f'{usd / 1e6:,.0f}'
    filled = 0
    for iso2, name in countries.items():
        d = {k: v.get(iso2) for k, v in data.items()}
        src = lambda *keys: 'World Bank, World Development Indicators ' + ', '.join(IND[k] for k in keys) + ': ' + SITE + IND[keys[0]]
        found = {}

        def put(qid, value, year, source, note=''):
            found[qid] = {'value': value, 'year': str(year), 'source': source + (f' ({note})' if note else ''), 'kind': 'found', 'by': BY, 'dt_added': now}

        if d['pop']:
            put('population_country', f"{d['pop'][0]:,.0f}", d['pop'][1], src('pop'))
        if d['merch'] and all(d[k] for k in ('food', 'agri', 'fuel', 'ores')):
            m, yr = d['merch']
            share = lambda *ks: sum(d[k][0] for k in ks) / 100
            ag, mi, oil = m * share('food', 'agri'), m * share('ores'), m * share('fuel')
            put('exports_agriculture', million(ag), yr, src('merch', 'food', 'agri'), 'food and agricultural raw materials, share of merchandise exports')
            put('exports_mining', million(mi), yr, src('merch', 'ores'), 'ores and metals, share of merchandise exports')
            put('exports_oil_gas', million(oil), yr, src('merch', 'fuel'), 'fuel, share of merchandise exports')
            if d['exp'] and d['exp'][0] > ag + mi + oil:
                put('exports_other', million(d['exp'][0] - ag - mi - oil), d['exp'][1], src('exp', 'merch'),
                    'exports of goods and services, less the three lines above')
        if d['elec']:
            put('electricity_access', f"{d['elec'][0]:.0f}", d['elec'][1], src('elec'), 'whole country')
        if d['water']:
            put('piped_water', f"{d['water'][0]:.0f}", d['water'][1], src('water'), 'safely managed drinking water, whole country; piped in the city is often lower')
        if d['sani']:
            put('sewer', f"{d['sani'][0]:.0f}", d['sani'][1], src('sani'), 'safely managed sanitation, whole country; a sewer connection is often lower')
        if d['traffic'] and d['pop']:
            put('road_deaths', f"{d['traffic'][0] * d['pop'][0] / 1e5:,.0f}", d['traffic'][1], src('traffic', 'pop'),
                f"{d['traffic'][0]:.1f} per 100,000 people, a WHO estimate, times the population")
        if d['fx']:
            put('currency', f"{d['fx'][0]:,.4g} to one US$", d['fx'][1], src('fx'), 'official rate; name the currency')
        if not found:
            continue
        place = db['places'].setdefault(iso2.lower(), {'name': name, 'answers': {}})
        place['name'] = name
        for qid, entry in found.items():
            entries = [e for e in place['answers'].get(qid, []) if e.get('by') != BY]   # keep every other source's entry
            place['answers'][qid] = [entry] + entries
        filled += 1
    db['dt_updated'] = now
    with open(DB, 'w', encoding='utf-8') as f:
        json.dump(db, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write('\n')
    print(f'{filled} countries written to {DB}')


if __name__ == '__main__':
    sys.exit(main())
