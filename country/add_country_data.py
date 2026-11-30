#!/usr/bin/env python3
"""Add the data sources a country reported to data-sources.json.

    python3 add_country_data.py country-data-togo.json

A country fills in the questionnaire page and returns the file it downloads. This reads that
file and does two things:

  1. Each source the country named that is not already on the list is added to
     data-sources.json, marked with the country and the date, with "reviewed": false.
     Read each one, set its topic and projects, then set "reviewed": true.
  2. It prints which questions the country answered and which it left blank, and which
     answers have no source. Questions most countries leave blank are the ones to reword.

The country's figures are not copied anywhere by this script: the site is public. Keep the
returned file itself with the country's records.

Run build_site.py afterwards.
"""
import datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    returned = json.load(open(sys.argv[1], encoding='utf-8'))
    if returned.get('kind') not in ('country-data', 'city-data'):
        sys.exit('add_country_data: this is not an answers file from the questionnaire')
    got = returned['data']
    where = ', '.join(v for v in got['place'].values() if v)
    LIST = os.path.join(HERE, '..', 'city' if returned['kind'] == 'city-data' else 'country', 'data-sources.json')   # each kind has its own list
    data = json.load(open(LIST, encoding='utf-8'))
    have = {s['url'].rstrip('/').lower() for s in data['sources']} | {s['name'].lower() for s in data['sources']}
    today = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d')
    added = 0
    for s in got['sources']:
        url = s.get('url', '').rstrip('/').lower()
        if s['name'].lower() in have or (url and url in have):   # a source with no web address is matched by name only
            continue
        n = sum(1 for x in data['sources'] if x['id'].startswith('reported-')) + 1
        data['sources'].append({'id': f'reported-{n}', 'name': s['name'], 'url': s.get('url', ''), 'covers': s.get('covers', ''),
                                'topic': 'reported by ' + ('cities' if returned['kind'] == 'city-data' else 'countries'), 'projects': [], 'from': where, 'added': today, 'reviewed': False})
        added += 1
        print(f"added source: {s['name']}  {s.get('url', '')}")
    json.dump(data, open(LIST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    answered = {a['id']: a for a in got['answers']}
    blank = [q['text'] for q in data['questions'] if q['id'] not in answered]
    unsourced = [a['question'] for a in got['answers'] if not a.get('source')]
    print(f"\n{where}: {len(answered)} of {len(data['questions'])} questions answered, {added} new sources")
    if blank:
        print('left blank:\n  ' + '\n  '.join(blank))
    if unsourced:
        print('answered with no source:\n  ' + '\n  '.join(unsourced))


if __name__ == '__main__':
    main()
