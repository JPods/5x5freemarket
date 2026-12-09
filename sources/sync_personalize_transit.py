#!/usr/bin/env python3
"""Copy into 5x5 what PersonalizeTransit.com holds, so a US city gets the same figures on both sites.

    python3 sources/sync_personalize_transit.py [path to personalizetransit/index.html]

Bill, 2026-12-08 (Q93): "should use the same data". Both sites ask the US Census for the 2020-2024 survey with
the same figures and rounding. Personalize Transit is the source for what the Census does not give:
  - STATE_ROAD_FACTOR (road miles per person, FHWA, by state) and STATE_WALK (Walk Score, by state) go into
    city/city.json lookup.states, where Best guess uses them for road miles and Walk Score;
  - ESTIMATE_NOTE, how the figures are to be read, goes into both questionnaires;
  - the Canadian city table (const DB) goes into sources/known.json under ca/<province>/<city>, so Best guess
    fills a Canadian city with the figures Personalize Transit shows.
Change them in Personalize Transit, then run this and rebuild both sites. Python standard library only.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PT = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/code/sites/personalizetransit/index.html')


def table(src, name):
    body = re.search(r'const ' + name + r'=\{(.*?)\};', src, re.S).group(1)
    return {k.upper(): float(v) for k, v in re.findall(r"'([a-z]{2})':([\d.]+)", body)}


def main():
    src = open(PT, encoding='utf-8').read()
    road, walk = table(src, 'STATE_ROAD_FACTOR'), table(src, 'STATE_WALK')
    note = re.search(r"const ESTIMATE_NOTE='([^']*)';", src).group(1)

    p = os.path.join(ROOT, 'city', 'city.json')
    city = json.load(open(p, encoding='utf-8'))
    q = city['site']['questionnaire']
    for code, st in q['lookup']['states'].items():
        st.pop('road_factor', None); st.pop('walk', None)
        if code in road:
            st['road_factor'] = road[code]
        if code in walk:
            st['walk'] = int(walk[code])
    q['lookup']['state_sources'] = {
        'road_miles': 'PersonalizeTransit.com: FHWA road miles per person for the state, times the population',
        'walk_score': 'PersonalizeTransit.com: the Walk Score average for the state'}
    q['estimate_note'] = note
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(city, f, indent=1, ensure_ascii=False)
        f.write('\n')

    p = os.path.join(ROOT, 'country', 'site.json')
    site = json.load(open(p, encoding='utf-8'))
    site['questionnaire']['estimate_note'] = note
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(site, f, indent=2, ensure_ascii=False)
        f.write('\n')
    canada(src)
    missing = sorted(set(q['lookup']['states']) - set(road))
    print(f'{len(road)} road factors, {len(walk)} walk scores, the note copied.' + (f' No factor for: {", ".join(missing)}' if missing else ''))


def canada(src):
    import datetime
    body = re.search(r'const DB=\{(.*?)\n\};', src, re.S).group(1)
    body = re.sub(r'/\*.*?\*/', '', body, flags=re.S)   # the US entries are commented out
    rows = re.findall(r'"([^"]+),([a-z]{2})":\s*\{pop:(\d+),hh:\s*(\d+),\s*carsHH:([\d.]+),roadMiles:\s*(\d+),\s*walkScore:(\d+)', body)
    path = os.path.join(HERE, 'known.json')
    db = json.load(open(path, encoding='utf-8'))
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    src_text = 'PersonalizeTransit.com, its table of Canadian cities'
    slug = lambda t: re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')
    for city, prov, pop, hh, cars, road, walk in rows:
        place = db['places'].setdefault(f'ca/{prov}/{slug(city)}', {'name': f'{city.title()}, {prov.upper()}', 'answers': {}})
        for qid, value in (('population', f'{int(pop):,}'), ('households', f'{int(hh):,}'), ('vehicles', cars),
                           ('road_miles', f'{int(road):,}'), ('walk_score', walk)):
            entries = [e for e in place['answers'].get(qid, []) if e.get('by') != 'personalize-transit']
            place['answers'][qid] = [{'value': value, 'year': '', 'source': src_text, 'kind': 'found', 'by': 'personalize-transit', 'dt_added': now}] + entries
    db['dt_updated'] = now
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(db, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write('\n')
    print(f'{len(rows)} Canadian cities into known.json')


if __name__ == '__main__':
    sys.exit(main())
