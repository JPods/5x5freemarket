"""Build the Country Package web pages from the package itself.

    python3 build_site.py

Reads, beside this script:
    projects/country-package.json   the projects and steps (made from the workbooks by xlsx_to_bundle.py)
    projects/safety_data.md         becomes safety.html
    projects/reciprocal-bonds.md    becomes bonds.html
    site.json                       the words of the home page and the resource links

Writes index.html, one CP-N.M.html per project, safety.html, bonds.html and resources.html.
The pages link to the workbooks and pictures in projects/; nothing is copied. Run it again after
the package changes. style.css is written by hand. Standard library only.

Who leads a step and which steps are gates are read as make_svgs.py reads them: "Lead:" on a
party's line makes that party the lead, on both the step is joint; priority 1 marks a gate."""
import glob, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LEADS = {'government': 'Government leads', 'innovator': 'Innovator leads', 'joint': 'Joint lead', 'none': 'No lead named'}


def esc(s):
    return html.escape(str(s), quote=True)


def read(path):
    with open(os.path.join(HERE, path), encoding='utf-8') as f:
        return f.read()


def write(name, text):
    text = re.sub(r'<a href="(https?://[^"]*)"', r'<a href="\1" target="_blank" rel="noopener"', text)   # every outside link opens in a new tab
    with open(os.path.join(HERE, name), 'w', encoding='utf-8') as f:
        f.write(text)
    print('wrote', name)


def must_exist(path, used_by):
    if not re.match(r'https?://', path) and not os.path.exists(os.path.join(HERE, path.split('#')[0])):
        sys.exit(f'{used_by}: {path} does not exist')
    return path


# ---- the package

def parts(action):
    """The description's labelled lines as a dict; a line without a label continues the one above."""
    out, key = {}, None
    for line in action['description'].split('\n'):
        m = re.match(r'([A-Z/]+): ?(.*)', line)
        if m:
            key = m.group(1); out[key] = m.group(2)
        elif key:
            out[key] += '\n' + line
    return out


def lead(p):
    g, i = 'Lead:' in p.get('GOVERNMENT', ''), 'Lead:' in p.get('INNOVATOR', '')
    return 'joint' if g and i else 'government' if g else 'innovator' if i else 'none'


def role(text):
    text = text.replace('Lead: ', '')
    return text[:1].upper() + text[1:]


def number(key):
    return key.split('-', 1)[1]            # CP-2.1 -> 2.1


def title(project):
    """'Country 2.1 Regulatory framework' -> '2.1 Regulatory framework'."""
    n = number(project['key'])
    return project['name'][project['name'].index(n):]


def workbook(project):
    hits = glob.glob(os.path.join(HERE, 'projects', number(project['key']) + '_*.xlsx'))
    if len(hits) != 1:
        sys.exit(f"{project['key']}: expected one workbook projects/{number(project['key'])}_*.xlsx, found {len(hits)}")
    return 'projects/' + os.path.basename(hits[0])


# ---- Markdown, the part the notes use

def inline(s):
    # A Markdown escape (Google Docs writes \~ \$ \# \[ \.) is held aside so its character stays literal.
    held = []
    s = re.sub(r'\\([\\`*_{}\[\]()#+\-.!~$|>])', lambda m: held.append(m.group(1)) or f'\x00{len(held) - 1}\x00', s)
    s = esc(s)
    s = re.sub(r'\*\*(\S(?:.*?\S)?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<![\w*])\*(\S(?:.*?\S)?)\*(?![\w*])', r'<em>\1</em>', s)
    s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', s)
    s = re.sub(r'(?<!["=>])(https?://[^\s<]+[^\s<.,;)])', r'<a href="\1">\1</a>', s)
    return re.sub(r'\x00(\d+)\x00', lambda m: esc(held[int(m.group(1))]), s)


def md_list(lines):
    """A list, '- ', '* ' or '1. ', with items indented under an item one level down.
    A line that starts no item continues the item before it."""
    items = []   # [indent, tag, text]
    for line in lines:
        m = re.match(r'( *)([-*] |\d+\. )(.*)', line)
        if m:
            items.append([len(m.group(1)), 'ul' if m.group(2)[0] in '-*' else 'ol', m.group(3).strip()])
        else:
            items[-1][2] += ' ' + line.strip()

    def level(i, indent):
        tag, html_, = items[i][1], ''
        while i < len(items) and items[i][0] >= indent:
            if items[i][0] > indent:
                sub, i = level(i, items[i][0])
                html_ = html_[:-5] + sub + '</li>'
                continue
            html_ += f'<li>{inline(items[i][2])}</li>'
            i += 1
        return f'<{tag}>{html_}</{tag}>', i

    return level(0, items[0][0])[0]


def markdown(text, base):
    """Headings, paragraphs, tables, lists and pictures. `base` is the folder the note is in:
    a picture's path is given from the page, not from the note. Returns (h1 text, html).
    A line of --- folds what follows: each ## section below it opens when the reader asks
    (a heading ending {open} starts open),
    so the top of the page stays short and the evidence stays on the page."""
    out, h1, blocks = [], '', re.split(r'\n\s*\n', text.strip())
    folded = opened = False
    for block in blocks:
        lines = block.split('\n')
        first = lines[0]
        m = re.match(r'(#+) (.*)', first)
        img = re.match(r'!\[([^\]]*)\]\(([^)]+)\)$', block.strip())
        if re.fullmatch(r'\s*([-*_])(\s*\1){2,}\s*', block):
            folded = True
            out.append('<hr>')
        elif m and folded and len(m.group(1)) == 2:
            # A heading ending {open} starts open (Bill, 2026-12-08: the solar budget is shown by default).
            title, start_open = re.subn(r'\s*\{open\}\s*$', '', m.group(2))
            out.append(('</details>' if opened else '') + f'<details class="fold"{" open" if start_open else ""}><summary>{inline(title)}</summary>')
            opened = True
        elif m:
            level = len(m.group(1))
            if level == 1:
                h1 = m.group(2)
            out.append(f'<h{level}>{inline(m.group(2))}</h{level}>')
        elif img:
            src = must_exist(base + img.group(2), 'picture in a note')
            out.append(f'<figure><img src="{esc(src)}" alt="{esc(img.group(1))}"></figure>')
        elif first.startswith('|'):
            rows = [[c.strip() for c in line.strip().strip('|').split('|')] for line in lines]
            head, body = rows[0], rows[2:]
            out.append('<div class="scroll"><table><thead><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in head) + '</tr></thead><tbody>'
                       + ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in body) + '</tbody></table></div>')
        elif re.match(r'[-*] |\d+\. ', first):
            out.append(md_list(lines))
        else:
            out.append('<p>' + inline(' '.join(l.strip() for l in lines)) + '</p>')
    if opened:
        out.append('</details>')
    return h1, '\n'.join(out)


# ---- pages

def shell(site, page_title, body, main_class=''):
    nav = [('../index.html', 'Home'), ('index.html#projects', 'Projects'), ('index.html#framework', 'Framework')]
    nav += [(n['page'], n['nav']) for n in site['notes'] if n.get('nav')] + [('questionnaire.html', 'Questionnaire'), ('resources.html', 'Resources')]
    links = ''.join(f'<a href="{h}">{esc(t)}</a>' for h, t in nav)
    cls = f' class="{main_class}"' if main_class else ''
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(page_title)} | {esc(site['site'])}</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
<header><nav><div class="brand"><a href="../index.html"><span>◎</span> {esc(site['site'])}</a> <b>|</b> <a href="index.html">{esc(site['title'])}</a></div><div class="navlinks">{links}</div></nav></header>
<main{cls}>
{body}
</main>
<footer>{esc(site['footer'])}</footer>
</body>
</html>
'''


def home(site, root, clusters, children, steps):
    hero, funded, intro = site['hero'], site['funded'], site['intro']
    count = sum(len(children[c['key']]) for c in clusters)
    b = [f'''<section class="hero" style="--hero:url({esc(must_exist(hero['image'], 'site.json hero'))})"><div class="hero-copy"><h1>{esc(hero['heading'])}</h1>
<h2>{'<br>'.join(esc(l) for l in hero['lines'])}</h2><div class="accent"></div><p>{esc(hero['text'])}</p>
<div class="buttons"><a class="button" href="#projects">Explore the {count} Projects →</a><a class="button secondary" href="#framework">How It Works</a></div></div></section>''']
    b.append('<div class="principles">' + ''.join(
        f'''<a href="{esc(must_exist(p['href'], 'site.json principles'))}"><span class="symbol">{esc(p['symbol'])}</span><div><strong>{esc(p['title'])}</strong><small>{esc(p['text'])}</small></div></a>'''
        for p in site['principles']) + '</div>')
    streams = ''.join(
        f'''<a class="stream stream{number(c['key'])}" href="#group-{number(c['key'])}"><strong>{esc(title(c))}<small>({len(children[c['key']])} projects)</small></strong><p>{esc(c['intent'])}</p></a>'''
        for c in clusters)
    b.append(f'''<div class="overview" id="framework"><section class="funding"><h2>{esc(funded['heading'])}</h2><p>{esc(funded['text'])} <strong>{esc(funded['strong'])}</strong></p>
<ul>{''.join(f'<li>{esc(i)}</li>' for i in funded['list'])}</ul></section>
<section class="framework"><h2>The Framework: {len(clusters)} Concurrent Workstreams</h2><div class="streams">{streams}</div>
<p class="concurrent">Concurrent workstreams: begin each as early as practical</p></section></div>''')
    b.append('<div class="feature-grid">' + ''.join(
        f'''<a class="feature" href="{esc(must_exist(f['href'], 'site.json features'))}"><img src="{esc(must_exist(f['image'], 'site.json features'))}" alt=""><div><strong>{esc(f['title'])}</strong><small>{esc(f['text'])}</small></div></a>'''
        for f in site['features']) + '</div>')
    b.append(f'''<section class="intro"><h2>{esc(intro['heading'])}</h2>{''.join(f'<p>{esc(p)}</p>' for p in intro['paragraphs'])}
<a class="button" href="bonds.html">Reciprocal accountability</a> <a class="button outline" href="projects/{site['package']}.xlsx">Download master action workbook</a>
<details><summary>View complete project map</summary><a href="projects/svg/{site['package']}.svg"><img class="diagram" src="projects/svg/{site['package']}.svg" alt="The {count} projects and {steps} steps of the {esc(root['name'])} on one page"></a></details></section>''')
    b.append(f'''<div id="projects"><h2>{esc(site['projects_heading'])}</h2><p>{esc(site['projects_text'])}</p></div>''')
    for c in clusters:
        tiles = ''
        for p in children[c['key']]:
            group = f" ({esc(p['group'])})" if p.get('group') else ''
            n = number(p['key'])
            name = title(p)[len(n) + 1:]
            tiles += f'''<a class="tile" href="{p['key']}.html"><span class="eyebrow">PROJECT {n} · {p['_count']} STEPS</span><h3>{esc(name)}{group}</h3><p>{esc(p['intent'])}</p><span>Explore project →</span></a>'''
        b.append(f'''<section id="group-{number(c['key'])}"><h2>{esc(title(c))}</h2><p>{esc(c['intent'])}</p><div class="tiles">{tiles}</div></section>''')
    return shell(site, site['title'], '\n'.join(b), 'home')


def project_page(site, project, cluster, actions):
    t = title(project)
    names = {i['href']: i['text'] for i in site['resources']['files']}      # a reference is shown by its name when the resources list has it
    rows = []
    for a in actions:
        p = parts(a)
        who = lead(p)
        gate = '<span class="gate" title="Gate: must be in place before the work goes on">◆ Gate</span>' if a.get('priority') == 1 else ''
        refs = [u for u in p.get('REFERENCES', '').split() if u != site['self_url']]
        ref_row = f'''<dt>References</dt><dd>{' · '.join(f'<a href="{esc(u)}">{esc(names.get(u, u))}</a>' for u in refs)}</dd>''' if refs else ''
        rows.append(f'''<li id="{a['key']}"><h3>{esc(a['action'])} {gate}</h3>
<p class="who"><span class="dot {who}"></span>{LEADS[who]}<span class="key">{a['key']}</span></p>
<dl><dt>Government</dt><dd>{esc(role(p.get('GOVERNMENT', '')))}</dd>
<dt>Innovator</dt><dd>{esc(role(p.get('INNOVATOR', '')))}</dd>
<dt>Evidence or decision</dt><dd>{esc(p.get('EVIDENCE/DECISION', ''))}</dd>
<dt>Completion</dt><dd>{esc(p.get('COMPLETION', ''))}</dd>{ref_row}</dl></li>''')
    svg = must_exist(f"projects/svg/{project['key']}.svg", project['key'])
    body = f'''<a href="index.html#group-{number(cluster['key'])}">← {esc(title(cluster))}</a>
<h1>{esc(t)}</h1>
<p class="lead">{esc(project['intent'])}</p>
<a class="button" href="{esc(workbook(project))}">Download action workbook</a> <a class="button outline" href="{svg}">Picture of the steps</a>
<section><h2>Steps and evidence</h2>
<p class="legend"><span class="dot government"></span>Government leads <span class="dot innovator"></span>Innovator leads <span class="dot joint"></span>Joint lead <span class="gate">◆ Gate</span> must be in place before the work goes on</p>
<ol class="steps">
{chr(10).join(rows)}
</ol>
<p>Assign named government and innovator personnel and deadlines in your local project copy.</p></section>
<section><h2>Verify independently</h2>
<p>The <a href="questionnaire.html">questionnaire</a> takes what you already know and writes one prompt for the whole {site['place_word']}, covering all four sectors.</p></section>'''
    return shell(site, t, body)


def note_page(site, note):
    h1, body = markdown(read(note['source']), os.path.dirname(note['source']) + '/')
    return shell(site, h1, body + f'''\n<p><a href="{esc(note['source'])}">This page as Markdown</a></p>''')


# Run the assessment (Q92, Bill 2026-12-08): copy the prompt and data, open the AI in a new tab. The page holds no AI key
# and sends nothing; the prompt (about 10,000 characters) is too long to pass reliably in a web address, so it is pasted.
RUN_AI = [('Claude', 'https://claude.ai/new'), ('ChatGPT', 'https://chatgpt.com/'), ('Gemini', 'https://gemini.google.com/app')]


def questionnaire(site, data):
    # One page: what the people of a place already know, the prompt built from it, and the list of data sources.
    # Used for the country and, from city/build_site.py, for a city: every word about the place comes from site and data.
    # The page works in the browser alone. Nothing is sent anywhere; the answers leave only as a file the person chooses to send.
    ids = {s['id'] for s in data['sources']}
    for q in data['questions']:
        for sid in q['sources']:
            if sid not in ids:
                sys.exit(f"build_site: question {q['id']} names source {sid}, which is not in data-sources.json")
    q = site['questionnaire']
    topics = []
    for s in data['sources']:
        if s['topic'] not in topics:
            topics.append(s['topic'])
    with_projects = any(s.get('projects') for s in data['sources'])
    table = ''
    for t in topics:
        rows = ''
        for s in (s for s in data['sources'] if s['topic'] == t):
            name = f'''<a href="{esc(s['url'])}">{esc(s['name'])}</a>''' if s['url'] else esc(s['name'])
            links = '<td>' + ' '.join(f'<a href="{k}.html">{number(k)}</a>' for k in s['projects']) + '</td>' if with_projects else ''
            rows += f'''<tr><td>{name}</td><td>{esc(s['covers'])}</td>{links}</tr>'''
        head = '<th>Projects</th>' if with_projects else ''
        table += f'<h3>{esc(t.capitalize())}</h3><div class="scroll"><table><tr><th>Source</th><th>What it covers</th>{head}</tr>{rows}</table></div>'
    payload = json.dumps({'open': site['prompt_open'], 'close': site['prompt_close'], 'brief': site['brief'], 'fund': data['fund'], 'place': q['place'], 'kind': q['kind'],
                          'sources': data['sources'], 'questions': data['questions'], 'lookup': q.get('lookup'), 'note': q['estimate_note']}, ensure_ascii=False).replace('</', '<\\/')
    text = ''.join(f'<p>{esc(p)}</p>' for p in q['text'])
    lk = q.get('lookup')
    # Best guess sits in the place row (Bill, 2026-12-08): type the place, press one button, and every blank row gets a figure.
    guess_button = f'<button type="button" id="lookup">{esc(lk["button"])}</button>' if lk else ''
    lookup = (f"""<p class="hint">{esc(lk['text'])}</p><p id="lookupstatus" role="status"></p><div class="buttons"><button type="button" id="draft">{esc(lk['draft']['button'])}</button></div>
<details class="more" id="draftbox"><summary>{esc(lk['draft']['paste_button'])}</summary><p>{esc(lk['draft']['text'])}</p>
<textarea id="draftreply" rows="5" placeholder="{esc(lk['draft']['placeholder'])}"></textarea><div class="buttons"><button type="button" id="draftfill">{esc(lk['draft']['paste_button'])}</button></div></details>"""
              if lk else '')
    # Where any question carries a guess, a key to the two outlines: a dashed box is a guess, a solid box a figure found or typed.
    legend = (f'''<p class="legend"><span class="guessed">{esc(q['legend']['guessed'])}</span> <span class="known">{esc(q['legend']['known'])}</span></p>'''
              if any(x.get('guess') for x in data['questions']) else '')
    place = ''.join(f'''<label>{esc(p['label'])} <input id="{p['id']}"></label>''' for p in q['place'])
    body = f'''<h1>{esc(q['heading'])}</h1>
<p class="lead">{esc(q['lead'])}</p>
{text}
<section class="keep"><p>{esc(q['save_text'])}</p>
<div class="buttons"><button type="button" id="save">Save my form</button> <button type="button" id="print">Print</button> <label class="filebutton">Open a saved form <input type="file" id="load" accept=".json"></label> <button type="button" id="clear">Clear this form</button></div></section>
<div class="work"><div class="inputs">
<section><h2>1. The place</h2>
<div class="place">{place}<label>Your name and office (optional) <input id="who"></label>{guess_button}</div>{lookup}
<details class="more" id="moredetails"><summary>More details</summary><div class="scroll"><table class="grid" id="factsmore"></table></div></details>
<details class="more"><summary>Your own sources: web addresses or documents</summary><p>{esc(q['new_sources_text'])}</p><div id="newsources"></div><button type="button" id="addsource">Add a source</button></details></section>
<section><h2>2. What you already know</h2><p>{esc(q['facts_text'])}</p>{legend}
<div class="scroll"><table class="grid" id="facts"></table></div></section>
</div><aside class="result">
<section><h2>3. {esc(q['fund_heading'])}</h2><p>{esc(q['fund_text'])}</p>
<div class="place"><label>Sliver saved each year, % <input id="sliver" inputmode="decimal"></label><label>Yearly return, % <input id="return" inputmode="decimal"></label></div>
<p id="fund"></p><p class="hint"><b>Note:</b> {esc(q['estimate_note'])}</p></section>
<section><h2>4. Your prompt</h2><p>{esc(q['prompt_text'])}</p>
<pre id="prompt"></pre>
<div class="buttons"><button type="button" id="copy">Copy AI prompt and data</button> <button type="button" id="save2">Or save</button></div>
<p class="hint">Run the assessment: each button copies the prompt and data and opens that AI in a new tab. Paste there (Ctrl+V, or Cmd+V on a Mac).</p>
<div class="buttons">{''.join(f'<button type="button" class="runai" data-url="{esc(u)}">Run in {esc(n)}</button> ' for n, u in RUN_AI)}</div>
<p id="runstatus" role="status"></p></section>
</aside></div>
<details class="more" id="sources"><summary>The data sources</summary><p>{esc(q['sources_text'])}</p>{table}</details>
<script>const DATA = {payload};</script>
<script src="known.js"></script>
<script src="questionnaire.js"></script>'''
    return shell(site, q['heading'], body, 'wide')


def known_js():
    """Our sources database (../sources/known.json) made small for the page: the first entry for each question,
    each source written once. Best guess reads it before asking any outside service."""
    path = os.path.join(HERE, '..', 'sources', 'known.json')
    db = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {'places': {}}
    src, index, places = [], {}, {}
    def at(text):
        if text not in index:
            index[text] = len(src)
            src.append(text)
        return index[text]
    for key, place in sorted(db['places'].items()):
        a = {qid: [e[0]['value'], e[0].get('year', ''), at(e[0]['source']), e[0].get('kind', 'found')]
             for qid, e in sorted(place.get('answers', {}).items()) if e}
        places[key] = {'n': place.get('name', key), 'a': a}
        if place.get('sources'):
            places[key]['s'] = place['sources']
    return ('// Made by build_site.py from ../sources/known.json; edit that, never this.\nwindow.KNOWN = '
            + json.dumps({'src': src, 'places': places}, ensure_ascii=False, separators=(',', ':')) + ';\n')


def resources(site):
    r = site['resources']
    links = lambda items: ''.join(f'''<li><a href="{esc(must_exist(i['href'], 'site.json resources'))}">{esc(i['text'])}</a></li>''' for i in items)
    body = f'''<h1>{esc(r['heading'])}</h1><p>{esc(r['text'])}</p><ul>{links(r['files'])}</ul><p>{esc(r['files_note'])}</p>
'''
    if r['international']:   # a city has none
        body += f'''<h2>{esc(r['international_heading'])}</h2><p>{esc(r['international_text'])}</p><ul>{links(r['international'])}</ul>'''
    return shell(site, r['heading'], body)


def main():
    site = json.loads(read('site.json'))
    build(site, json.loads(read('data-sources.json')), json.loads(read(f"projects/{site['package']}.json"))['data'])


def build(site, sources, data):
    # Every page of one site. The country calls it with its own files; ../city/build_site.py calls it
    # with the same package after the city's differences are applied.
    projects, actions = data['project'], data['action']
    root = next(p for p in projects if not p.get('parent'))
    clusters = [p for p in projects if p.get('parent') == root['key']]
    children = {c['key']: [p for p in projects if p.get('parent') == c['key']] for c in clusters}
    by_project = {}
    for a in sorted(actions, key=lambda a: a['sequence']):
        by_project.setdefault(a['project'], []).append(a)
    pages = 0
    for c in clusters:
        for p in children[c['key']]:
            p['_count'] = len(by_project.get(p['key'], []))
            write(p['key'] + '.html', project_page(site, p, c, by_project.get(p['key'], [])))
            pages += 1
    for note in site['notes']:
        write(note['page'], note_page(site, note))
    write('questionnaire.html', questionnaire(site, sources))
    write('known.js', known_js())
    write('resources.html', resources(site))
    write('index.html', home(site, root, clusters, children, len(actions)))
    print(f'{pages} project pages, {len(actions)} steps')


if __name__ == '__main__':
    main()
