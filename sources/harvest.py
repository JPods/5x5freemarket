#!/usr/bin/env python3
"""Add returned questionnaire forms to the sources database (known.json).

    python3 sources/harvest.py ~/Downloads/us_ok_tulsa_2026_12_08.json [more forms...]

A form saved from the Country or City questionnaire carries its place key (us/ok/tulsa, ng/lagos, ng) and
every figure the person kept, with its source. Each figure goes in under its place and question, newest first,
beside what the database already holds; a figure with the same value and source is not added twice. The
person's own sources go into the place's source list. The next build puts the database on the site, so the
next person to press Best guess for that place starts from what this one taught us (Bill, 2026-12-08).
Allie runs this on the forms that come back: she is the memory of sources; the public page never calls her.
Python standard library only.
"""
import datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, 'known.json')


def harvest(db, path, now):
    form = json.load(open(path, encoding='utf-8'))
    data = form.get('data') or {}
    key = data.get('place_key')
    if not key:
        return f'{path}: no place_key, so the place is unknown. Saved before 2026-12-08? Open it on the page and save it again.'
    p = data.get('place') or {}
    place = db['places'].setdefault(key, {'name': ', '.join(v for v in (p.get('city'), p.get('state'), p.get('country')) if v) or key, 'answers': {}})
    by = 'form:' + (data.get('who') or os.path.basename(path))
    added = 0
    for a in data.get('answers', []):
        if not str(a.get('value', '')).strip():
            continue
        entries = place.setdefault('answers', {}).setdefault(a['id'], [])
        if any(e['value'] == a['value'] and e['source'] == a.get('source', '') for e in entries):
            continue
        # A figure the person typed or a lookup found is kept as found; an AI draft or an estimate stays one.
        kind = a.get('kind') if a.get('kind') in ('draft', 'guess') else 'found'
        entries.insert(0, {'value': a['value'], 'year': '', 'source': a.get('source', '') or 'given by ' + by[5:], 'kind': kind,
                           'by': by, 'dt_added': now, 'dt_form': form.get('dt_exported', '')})
        added += 1
    have = {(s.get('url') or s.get('name')) for s in place.get('sources', [])}
    new = [s for s in data.get('sources', []) if (s.get('url') or s.get('name')) and (s.get('url') or s.get('name')) not in have]
    if new:
        place.setdefault('sources', []).extend({k: s.get(k, '') for k in ('name', 'url', 'covers')} for s in new)
    return f'{path}: {key}, {added} figures and {len(new)} sources added'


def main(paths):
    if not paths:
        print(__doc__)
        return 1
    db = json.load(open(DB, encoding='utf-8'))
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    for path in paths:
        print(harvest(db, path, now))
    db['dt_updated'] = now
    with open(DB, 'w', encoding='utf-8') as f:
        json.dump(db, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write('\n')
    print('Rebuild both sites to put it on the page: (cd country && python3 build_site.py) && (cd city && python3 build_site.py)')


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
