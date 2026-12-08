#!/usr/bin/env python3
"""Build the City Package pages: python3 build_site.py

The City Package is the Country Package with a city's differences applied. Nothing about the
package is written twice:

    ../country/site.json, ../country/projects/country-package.json, ../country/projects/*.md
        the words, the projects and steps, and the notes: edit them there
    city.json
        only what differs for a city: the terms, the first paragraph of the introduction, the
        questionnaire and prompt, and the projects, steps and note passages that read differently
    data-sources.json
        the city's own questions, data sources and fund settings

This writes the same pages as the country build, and beside them:

    projects/city-package.json      the city's projects and steps
    projects/city-actions.md        the same as a list
    projects/*.md                   the notes, in city words

The pages link to workbooks and pictures of the steps. Make them after the first run, and again
whenever the package changes, then run this once more:

    python make_workbooks.py                                  (needs openpyxl)
    python make_svgs.py projects/city-package.json            (the tool named in ../country/README.md)

Pictures, PDFs and the staging example are not copied: the city pages point to ../country.
style.css and questionnaire.js here are copies made by this build; edit the ones in ../country.
Never edit a page here by hand.
"""
import datetime, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
COUNTRY = os.path.join(HERE, '..', 'country')
sys.path.insert(0, COUNTRY)
import build_site as country

country.HERE = HERE   # read and write in this folder


def load(folder, name):
    with open(os.path.join(folder, name), encoding='utf-8') as f:
        return f.read()


def save(name, text):
    os.makedirs(os.path.dirname(os.path.join(HERE, name)), exist_ok=True)
    with open(os.path.join(HERE, name), 'w', encoding='utf-8') as f:
        f.write(text)


def in_city_words(x, terms):
    if isinstance(x, str):
        for old, new in terms:
            x = x.replace(old, new)
        return x
    if isinstance(x, list):
        return [in_city_words(i, terms) for i in x]
    if isinstance(x, dict):
        return {k: in_city_words(v, terms) for k, v in x.items()}
    return x


def merge(base, over):
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            merge(base[k], v)
        else:
            base[k] = v


def swap(text, pairs, where):
    for old, new in pairs:
        if old not in text:
            sys.exit(f'city.json, {where}: the country text no longer holds "{old}"')
        text = text.replace(old, new)
    return text


def shared(path):
    # A file the city does not have a copy of is read from the country folder.
    return path if re.match(r'https?://|projects/', path) else '../country/' + path


def main():
    city = json.loads(load(HERE, 'city.json'))
    terms = city['terms']

    site = in_city_words(json.loads(load(COUNTRY, 'site.json')), terms)
    merge(site, city['site'])
    site['intro']['paragraphs'].insert(0, city['intro_first'])
    site['hero']['image'] = shared(site['hero']['image'])
    for f in site['features']:
        f['image'] = shared(f['image'])
    for f in site['resources']['files']:
        f['href'] = shared(f['href'])

    data = in_city_words(json.loads(load(COUNTRY, 'projects/country-package.json'))['data'], terms)
    projects = {p['key']: p for p in data['project']}
    actions = {a['key']: a for a in data['action']}
    for key, over in city['projects'].items():
        merge(projects[key], over)
    for key, over in city['actions'].items():
        a = actions[key]
        a['action'] = over.get('action', a['action'])
        a['description'] = swap(a['description'], over.get('replace', []), key)
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')   # every stored time is UTC
    save('projects/city-package.json', json.dumps({'version': 1, 'kind': 'project', 'source': '../country/projects/country-package.json and city.json',
                                                   'dt_exported': now, 'timezone': 'UTC', 'data': data}, ensure_ascii=False, indent=1))

    for note in site['notes']:
        text = in_city_words(load(COUNTRY, note['source']), terms)
        text = swap(text, city['notes'].get(note['source'], []), note['source'])
        text = text.replace('](images/', '](../../country/projects/images/').replace('](sources/', '](../country/sources/')
        save(note['source'], text)

    root = next(p for p in data['project'] if not p.get('parent'))
    lines = [f"# {root['name']}: draft action library", '', root['intent'], '']
    for p in data['project']:
        if p is root:
            continue
        level = '#' if p['parent'] == root['key'] else '##'
        group = f" ({p['group']})" if p.get('group') else ''
        lines += [f"{level} {country.title(p)}{group}", '', p['intent'], '']
        for a in sorted((a for a in data['action'] if a['project'] == p['key']), key=lambda a: a['sequence']):
            parts = country.parts(a)
            lines += [f"- [ ] **{a['action']}**: {country.LEADS[country.lead(parts)]}. Evidence/decision: {parts.get('EVIDENCE/DECISION', '')}", '']
    save('projects/city-actions.md', '\n'.join(lines))

    for name in ('style.css', 'questionnaire.js'):   # known.js is written by the shared build from ../sources/known.json
        shutil.copyfile(os.path.join(COUNTRY, name), os.path.join(HERE, name))
    country.build(site, json.loads(load(HERE, 'data-sources.json')), data)


if __name__ == '__main__':
    main()
