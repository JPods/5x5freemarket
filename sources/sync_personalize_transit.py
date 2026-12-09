#!/usr/bin/env python3
"""Copy into 5x5 what PersonalizeTransit.com holds, so a US city gets the same figures on both sites.

    python3 sources/sync_personalize_transit.py [path to personalizetransit/index.html]

Bill, 2026-12-08 (Q93): "should use the same data". Both sites ask the US Census for the 2020-2024 survey with
the same figures and rounding. Personalize Transit is the source for what the Census does not give:
  - STATE_ROAD_FACTOR (road miles per person, FHWA, by state) and STATE_WALK (Walk Score, by state) go into
    city/city.json lookup.states, where Best guess uses them for road miles and Walk Score;
  - ESTIMATE_NOTE, how the figures are to be read, goes into both questionnaires.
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
    missing = sorted(set(q['lookup']['states']) - set(road))
    print(f'{len(road)} road factors, {len(walk)} walk scores, the note copied.' + (f' No factor for: {", ".join(missing)}' if missing else ''))


if __name__ == '__main__':
    sys.exit(main())
