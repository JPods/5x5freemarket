/* Questionnaire: builds one prompt for a place (a country, or a city) from what its people already know.
   Written by hand, in country/. The city build copies it. build_site.py puts the place fields, questions,
   sources, prompt and fund settings into the page as DATA, so this file holds no words about any one place.
   Nothing is sent anywhere. Answers are kept in this browser and leave only as a file the person downloads. */
(function () {
  const KEY = DATA.kind + '-answers';
  const $ = id => document.getElementById(id);
  const sourceById = Object.fromEntries(DATA.sources.map(s => [s.id, s]));
  const blank = () => ({ place: {}, who: '', answers: {}, sources: [], sliver: String(DATA.fund.sliver_percent), ret: String(DATA.fund.return_percent) });
  let state = blank();

  function el(tag, attrs, children) {
    const e = document.createElement(tag);
    for (const k in (attrs || {})) e.setAttribute(k, attrs[k]);
    (children || []).forEach(c => e.append(c));
    return e;
  }

  // A grid, one row a question. The key questions (core in data-sources.json) show; the rest fold under More details.
  // Every row shows its best figure: what was found or typed, else our guess. Guesses are worked out, never stored, so a
  // guess built on the population moves when the population does. Bill, 12-08: a guess off by 10x is better than none,
  // and the outline tells a guess (dashed: ours, or an AI's draft) from a figure found in a public source or typed (solid).
  const rows = {};
  const sig2 = n => { const d = Math.max(0, 1 - Math.floor(Math.log10(Math.abs(n) || 1))); return Number(n.toPrecision(2)).toLocaleString('en-US', { maximumFractionDigits: d }); };
  function guess(q) {
    const g = q.guess;
    if (!g) return null;
    if ('value' in g) return { value: g.value, source: 'Guess: ' + g.basis, kind: 'guess' };
    const base = num(answer(DATA.questions.find(x => x.id === g.from)).value);
    return base ? { value: sig2(base * g.times), source: 'Guess: ' + g.basis + ', times the ' + g.from.replace(/_/g, ' '), kind: 'guess' } : null;
  }
  function answer(q) {
    const a = state.answers[q.id];
    return a && a.value ? Object.assign({ kind: 'yours' }, a) : guess(q) || { value: '', source: '', kind: '' };
  }
  const outline = kind => kind === 'guess' || kind === 'draft' ? 'guessed' : kind ? 'known' : '';

  function drawFacts() {
    const grid = (box, list) => {
      box.textContent = '';
      box.append(el('tr', {}, ['Question', 'Figure', 'Where it comes from, and when'].map(h => el('th', {}, [h]))));
      let sector = '';
      list.forEach(q => {
        if (q.sector !== sector) { sector = q.sector; box.append(el('tr', { class: 'sector' }, [el('th', { colspan: '3' }, [sector])])); }
        const input = (field, label) => {
          const i = el('input', { 'aria-label': q.text + ': ' + label, placeholder: field === 'source' && q.sources.length ? sourceById[q.sources[0]].name : '' });
          i.addEventListener('input', () => {
            // Typing in a guessed row makes the row theirs: the figure they keep is one they understand.
            const a = answer(q);
            state.answers[q.id] = { value: field === 'value' ? i.value : a.value, source: field === 'source' ? i.value : (a.kind === 'guess' ? '' : a.source), kind: 'yours' };
            if (!state.answers[q.id].value) delete state.answers[q.id];
            changed();
          });
          return i;
        };
        const ask = el('td', {}, [q.text]);
        if (q.unit) ask.append(' ', el('span', { class: 'unit' }, [q.unit]));
        const look = q.sources.map(id => sourceById[id]).filter(s => s.url);
        if (look.length) ask.append(' ', el('a', { href: look[0].url, target: '_blank', rel: 'noopener', class: 'look',
          title: 'Look it up: ' + q.sources.map(id => sourceById[id].name).join(' · ') }, ['look it up']));
        rows[q.id] = { v: input('value', 'Figure'), s: input('source', 'Where it comes from') };
        box.append(el('tr', {}, [ask, el('td', { class: 'v' }, [rows[q.id].v]), el('td', { class: 's' }, [rows[q.id].s])]));
      });
    };
    const more = DATA.questions.filter(q => !q.core);
    grid($('facts'), DATA.questions.filter(q => q.core));
    grid($('factsmore'), more);
    $('moredetails').hidden = !more.length;
    paint();
  }

  // Put each row's best figure in its boxes, and its outline. The box being typed in is left alone.
  function paint() {
    DATA.questions.forEach(q => {
      const a = answer(q), r = rows[q.id];
      [['v', a.value], ['s', a.source]].forEach(([f, text]) => {
        if (document.activeElement !== r[f]) r[f].value = text || '';
        r[f].className = outline(a.kind);
      });
      // As in a spreadsheet: a figure sits right, words sit left.
      r.v.classList.toggle('words', /[a-z]{3}/i.test(String(a.value || '').replace(/US\$|per|to one/gi, '')));
    });
    const more = DATA.questions.filter(q => !q.core).map(answer);
    const found = more.filter(a => outline(a.kind) === 'known').length, guessed = more.filter(a => outline(a.kind) === 'guessed').length;
    $('moredetails').querySelector('summary').textContent = 'More details: ' + more.length + ' questions, ' + found + ' found, ' + guessed + ' guessed';
  }

  function drawSources() {
    const box = $('newsources');
    box.textContent = '';
    state.sources.forEach((s, n) => {
      const input = (field, label, cls) => {
        const i = el('input', { 'aria-label': label, placeholder: label, class: cls });
        i.value = s[field] || '';
        i.addEventListener('input', () => { s[field] = i.value; changed(); });
        return i;
      };
      const remove = el('button', { type: 'button' }, ['Remove']);
      remove.addEventListener('click', () => { state.sources.splice(n, 1); drawSources(); changed(); });
      box.append(el('div', { class: 'factrow' }, [input('name', 'Name of the source', 's'), input('url', 'Web address, or where it is held', 's'), input('covers', 'What it covers', 's'), remove]));
    });
  }

  const num = text => parseFloat(String(text || '').replace(/[^0-9.]/g, ''));
  const money = m => 'US$ ' + (m >= 1000 ? (m / 1000).toFixed(m >= 10000 ? 0 : 1) + ' billion' : m.toFixed(m >= 10 ? 0 : 1) + ' million');

  // The fund: the same sum saved at the end of every year, earning r a year, principal never spent.
  function fund() {
    const ins = DATA.fund.inputs.map(id => answer(DATA.questions.find(q => q.id === id)));
    const base = ins.reduce((sum, a) => sum + (num(a.value) || 0), 0);
    const pct = num(state.sliver), r = num(state.ret) / 100;
    if (!base || !pct) return '';
    const yearly = base * pct / 100;
    const at = n => r ? yearly * (Math.pow(1 + r, n) - 1) / r : yearly * n;
    const lines = DATA.fund.years.map(n => 'After ' + n + ' years: a fund of ' + money(at(n)) + ', earning ' + money(at(n) * r) + ' a year.');
    return (ins.some(a => outline(a.kind) === 'guessed') ? 'An estimate: some of these figures are guesses.\n' : '') + DATA.fund.base_label + ': ' + money(base) + ' a year. A ' + pct + '% sliver is ' + money(yearly) + ' a year. Saved every year, earning ' + num(state.ret) + '% a year, principal never spent.\n' + lines.join('\n');
  }

  function prompt() {
    let open = DATA.open;
    DATA.place.forEach(p => { open = open.replace(p.token, state.place[p.id] || p.token); });
    const sectors = [...new Set(DATA.questions.map(q => q.sector))];
    const has = q => outline(answer(q).kind) === 'known', guessed = q => outline(answer(q).kind) === 'guessed';
    const bySector = (keep, line) => sectors.map(s => {
      const rows = DATA.questions.filter(q => q.sector === s && keep(q)).map(line);
      return rows.length ? s.toUpperCase() + '\n' + rows.join('\n') : '';
    }).filter(Boolean);
    const known = bySector(has, q => {
      const a = answer(q);
      return '- ' + q.text + ': ' + a.value + (q.unit ? ' ' + q.unit : '') + (a.source ? '. Source: ' + a.source : '. No source given');
    });
    const guesses = bySector(guessed, q => { const a = answer(q); return '- ' + q.text + ': ' + a.value + (q.unit ? ' ' + q.unit : '') + '. ' + a.source; });
    const asked = bySector(q => !has(q) && !guessed(q), q => '- ' + q.text + (q.unit ? ' (' + q.unit + ')' : ''));
    const listed = DATA.sources.map(s => '- ' + s.name + (s.url ? ': ' + s.url : ''));
    const mine = state.sources.filter(s => s.name).map(s => '- ' + s.name + (s.url ? ': ' + s.url : '') + (s.covers ? ' (' + s.covers + ')' : ''));
    const parts = [open, 'NOTE: ' + DATA.note + ' Say so where the brief gives a figure for the whole network.'];
    if (known.length) parts.push('What we already know. Check each figure, and say where you find a different one:\n\n' + known.join('\n\n'));
    if (guesses.length) parts.push('Our guesses. Each is rough. Replace each with the real figure and its source:\n\n' + guesses.join('\n\n'));
    if (asked.length) parts.push('What we do not yet know. Find each of these:\n\n' + asked.join('\n\n'));
    parts.push(DATA.brief.task);
    parts.push(DATA.brief.baseline);
    DATA.brief.sectors.forEach(s => parts.push(s));
    if (fund()) parts.push(DATA.brief.fund_check + '\n' + fund());
    if (mine.length) parts.push('Our own sources. Use these first:\n' + mine.join('\n'));
    parts.push(DATA.brief.sources + '\n' + listed.join('\n'));
    parts.push(DATA.close);
    return parts.join('\n\n');
  }

  function results() {
    $('fund').innerText = fund() || DATA.fund.empty;
    $('prompt').textContent = prompt();
  }

  function changed() {
    DATA.place.forEach(p => { state.place[p.id] = $(p.id).value; });
    state.who = $('who').value; state.sliver = $('sliver').value; state.ret = $('return').value;
    localStorage.setItem(KEY, JSON.stringify(state));
    paint(); results();
  }

  function show() {
    DATA.place.forEach(p => { $(p.id).value = state.place[p.id] || ''; });
    $('who').value = state.who; $('sliver').value = state.sliver; $('return').value = state.ret;
    drawFacts(); drawSources(); results();
  }

  function bundle() {
    // The same shape as the package bundle. Every stored time is UTC.
    const answers = DATA.questions.filter(q => (state.answers[q.id] || {}).value)
      .map(q => Object.assign({ id: q.id, question: q.text, unit: q.unit }, state.answers[q.id]));
    return { version: 1, kind: DATA.kind, dt_exported: new Date().toISOString(),
             data: { place: state.place, place_key: placeKeys().pop() || '', who: state.who, sliver_percent: num(state.sliver), return_percent: num(state.ret), fund: fund(),
                     answers: answers, sources: state.sources.filter(s => s.name) } };
  }

  // The Census button (city page only). Sends the state's code and the key to the US Census Bureau, nothing else;
  // the city is matched here, in the browser, against the state's list of places. Fills blanks only.
  let sayFirst = '';   // what Best guess took from our sources database, said before what the lookup found
  const say = t => { $('lookupstatus').textContent = [sayFirst, t].filter(Boolean).join(' '); };

  // Our sources database (sources/known.json, put on the page as known.js by the build). Figures found before, for a
  // country or a city, each with its source: the World Bank for every country, and what returned forms taught us.
  // Bill, 2026-12-08: "start building a database of sources for all the question values". Fills blanks only.
  const KNOWN = window.KNOWN || { src: [], places: {} };
  function placeKeys() {
    const parts = placeParts();
    return parts.length ? [...new Set([parts[0], parts.join('/')])] : [];
  }
  function knownFill() {
    const done = { filled: [], kept: [] };
    const parts = placeParts(), keys = placeKeys();
    if (parts.length === 2 && !KNOWN.places[keys[1]]) {   // "Canada, Mississauga": the city under any of the country's states
      const k = Object.keys(KNOWN.places).find(k => k.startsWith(parts[0] + '/') && k.endsWith('/' + parts[1]) && k.split('/').length === 3);
      if (k) keys[1] = k;
    }
    keys.slice().reverse().forEach(key => {   // the city's own figures first, then the country's
      const place = KNOWN.places[key];
      if (!place) return;
      Object.entries(place.a || {}).forEach(([id, [value, year, src, kind]]) => {
        const r = fillBlank(id, value, year, KNOWN.src[src], kind === 'draft' || kind === 'guess' ? kind : 'found');
        if (r) done[r].push(DATA.questions.find(q => q.id === id).text.toLowerCase());
      });
    });
    return done;
  }

  // Fill one answer if it is blank. Returns 'filled', 'kept' or ''. The year has no column of its own (Bill, 12-08:
  // a city's figures barely move from one year to the next at the scale of this decision); it leads the source text.
  function fillBlank(id, value, year, source, kind) {
    if (!DATA.questions.some(q => q.id === id) || value === '' || value == null) return '';
    if ((state.answers[id] || {}).value) return 'kept';
    state.answers[id] = { value: String(value), source: [year, source].filter(Boolean).join(', '), kind: kind || 'found' };
    return 'filled';
  }

  // Outside the US: population from Wikidata. The city name goes to Wikidata; nothing else.
  async function lookupWorld(cityText, whereText) {
    const W = 'https://www.wikidata.org/w/api.php?format=json&origin=*&';
    say('Asking Wikidata for ' + state.place.city + '…');
    try {
      const found = await (await fetch(W + 'action=wbsearchentities&type=item&language=en&limit=10&search=' + encodeURIComponent(state.place.city))).json();
      const ids = (found.search || []).map(s => s.id);
      if (!ids.length) { say('Wikidata has no place named "' + state.place.city + '". Check the spelling, or let an AI draft the figures.'); return; }
      const ents = Object.values((await (await fetch(W + 'action=wbgetentities&props=claims|labels&languages=en&ids=' + ids.join('|'))).json()).entities || {});
      const pop = e => (e.claims.P1082 || []).map(c => ({
        n: parseFloat(c.mainsnak.datavalue && c.mainsnak.datavalue.value.amount),
        year: ((((c.qualifiers || {}).P585 || [])[0] || {}).datavalue || { value: { time: '' } }).value.time.slice(1, 5),
        rank: c.rank })).filter(p => isFinite(p.n)).sort((a, b) => (b.rank === 'preferred') - (a.rank === 'preferred') || b.year - a.year)[0];
      const country = e => (((e.claims.P17 || [])[0] || {}).mainsnak || {}).datavalue;
      let places = ents.filter(e => pop(e));
      const countryIds = [...new Set(places.map(country).filter(Boolean).map(d => d.value.id))];
      const names = countryIds.length ? (await (await fetch(W + 'action=wbgetentities&props=labels&languages=en&ids=' + countryIds.join('|'))).json()).entities : {};
      const countryName = e => { const d = country(e); return d && names[d.value.id] ? names[d.value.id].labels.en.value : ''; };
      if (whereText) places = places.filter(e => countryName(e).toLowerCase().includes(whereText) || whereText.includes(countryName(e).toLowerCase()));
      if (!places.length) { say('Wikidata has no population for "' + state.place.city + '"' + (whereText ? ' in ' + state.place.state : '') + '. Let an AI draft the figures.'); return; }
      const best = places.sort((a, b) => pop(b).n - pop(a).n)[0], p = pop(best), F = DATA.lookup.world.fill, src = id => DATA.lookup.world.source.replace('{id}', id);
      const done = { filled: [], kept: [] }, note = (r, id) => { if (r) done[r].push(DATA.questions.find(q => q.id === id).text.toLowerCase()); };
      note(fillBlank(F.city, Math.round(p.n).toLocaleString('en-US'), p.year, src(best.id)), F.city);
      // The country page also asks the country's population: the same Wikidata answer names the country, so ask for its figure too.
      const c = country(best);
      if (F.country && c) {
        const ce = ((await (await fetch(W + 'action=wbgetentities&props=claims&ids=' + c.value.id)).json()).entities || {})[c.value.id];
        const cp = ce && pop(ce);
        if (cp) note(fillBlank(F.country, Math.round(cp.n).toLocaleString('en-US'), cp.year, src(c.value.id)), F.country);
      }
      drawFacts(); changed();
      say('Found ' + best.labels.en.value + ', ' + countryName(best) + '. ' + (done.filled.length ? 'Filled: ' + done.filled.join(', ') + '. ' : '') +
          (done.kept.length ? 'Kept the figure already there for: ' + done.kept.join(', ') + '. ' : '') +
          'That is what a public source gives outside the US; the rest is ' + (DATA.questions.some(q => q.guess) ? 'our guess, ' : '') + 'for you or an AI\'s draft.');
    } catch (e) { say('The Wikidata lookup failed (' + e.message + '). Let an AI draft the figures, or enter them by hand.'); }
  }

  async function lookup() {
    const L = DATA.lookup;
    const cityText = (state.place.city || '').trim().toLowerCase();
    const stateText = (state.place.state || state.place.country || '').trim().toLowerCase();
    const st = Object.entries(L.states || {}).find(([code, s]) => code.toLowerCase() === stateText || s.name.toLowerCase() === stateText);
    sayFirst = '';
    const k = knownFill();
    if (k.filled.length || k.kept.length) {
      drawFacts(); changed();
      sayFirst = 'Our sources database filled ' + k.filled.length + (k.filled.length === 1 ? ' figure' : ' figures') +
                 (k.kept.length ? ' and kept ' + k.kept.length + ' already there' : '') + '.';
    }
    if (!cityText) { say('Enter the city above for its own figures too.'); return; }
    if (!st) { lookupWorld(cityText, placeParts()[0] === 'ca' ? 'canada' : stateText.replace(/^(the )?(usa|us|united states)$/, '')); return; }
    const vars = [...new Set(Object.values(L.fill).flatMap(f => f.get ? [f.get] : f.ratio))];
    const url = L.url.replace('{year}', L.year).replace('{vars}', vars.join(',')).replace('{fips}', st[1].fips).replace('{key}', L.key);
    say('Asking the US Census Bureau for the places in ' + st[1].name + '…');
    let rows;
    try {
      const r = await fetch(url);
      if (!r.ok) throw new Error('the Census Bureau answered ' + r.status);
      rows = await r.json();
    } catch (e) { say('The Census lookup failed (' + e.message + '). Enter the figures by hand.'); return; }
    const head = rows[0], col = name => head.indexOf(name);
    // "Tulsa city, Oklahoma" → "tulsa"; a city or town is preferred to a census-designated place of the same name.
    const bare = name => name.toLowerCase().replace(/,.*$/, '').replace(/\s+(city|town|village|borough|municipality|cdp|city and borough|consolidated government.*|metropolitan government.*|unified government.*|urban county)( \(balance\))?$/, '').trim();
    const rank = row => { const b = bare(row[col('NAME')]); return (b === cityText ? 4 : b.startsWith(cityText) ? 2 : 0) + (/ cdp,/i.test(row[col('NAME')]) ? 0 : 1); };
    const best = rows.slice(1).filter(r => rank(r) >= 2).sort((a, b) => rank(b) - rank(a) || b[col(vars[0])] - a[col(vars[0])])[0];
    if (!best) { say('No place named "' + state.place.city + '" in the Census list for ' + st[1].name + '. Check the spelling, or enter the figures by hand.'); return; }
    const v = name => parseFloat(best[col(name)]);
    const filled = [], kept = [];
    Object.entries(L.fill).forEach(([id, f]) => {
      const n = f.get ? v(f.get) : v(f.ratio[0]) / v(f.ratio[1]);
      if (!isFinite(n) || n < 0) return;   // the Census marks a missing figure with a large negative number
      const r = fillBlank(id, (f.prefix || '') + (f.digits ? n.toFixed(f.digits) : Math.round(n).toLocaleString('en-US')), '', L.source);
      (r === 'kept' ? kept : filled).push(DATA.questions.find(q => q.id === id).text);
    });
    // Road miles and Walk Score from the state's averages, the same figures PersonalizeTransit.com uses (Q93). Estimates: dashed.
    const pop = v(vars[0]), S = L.state_sources || {};
    if (st[1].road_factor && pop > 0 && fillBlank('road_miles', Math.round(pop * st[1].road_factor).toLocaleString('en-US'), '', S.road_miles, 'guess') === 'filled') filled.push('Road miles (estimate)');
    if (st[1].walk && fillBlank('walk_score', String(st[1].walk), '', S.walk_score, 'guess') === 'filled') filled.push('Walk Score (estimate)');
    drawFacts(); changed();
    say('Found ' + best[col('NAME')] + '. Filled: ' + (filled.join(', ') || 'nothing') + '.' + (kept.length ? ' Kept the figure already there for: ' + kept.join(', ') + '.' : '') + ' Check each figure below.');
  }

  DATA.place.map(p => p.id).concat(['who', 'sliver', 'return']).forEach(id => $(id).addEventListener('input', changed));
  // An AI drafts what no public source gives. The request asks for the answers in the same shape the page saves,
  // and the reply is read back into the blank figures, each marked as a draft. Nothing is sent from this page.
  function draftRequest() {
    const where = [state.place.city, state.place.state || state.place.country].filter(Boolean).join(', ') || 'the place';
    const blank = DATA.questions.filter(q => !(state.answers[q.id] || {}).value);
    // Their own sources come first; after each question, the source we would look in (Bill, 2026-12-08).
    const have = new Set(state.sources.map(s => s.url || s.name));
    const own = state.sources.filter(s => s.name || s.url).concat(placeKeys().flatMap(k => (KNOWN.places[k] || {}).s || []).filter(s => !have.has(s.url || s.name)));
    return 'Draft figures for ' + where + '. For each question below, give the most recent figure you can find, the year it is for, and the source ' +
      '(the name of the publication and a web address). Use local figures and the local currency, and say which currency. ' +
      'Where you cannot find a figure, estimate it and say in the source how you estimated it; where you cannot estimate it, leave it out.\n\n' +
      (own.length ? 'Look first in these sources, which we were given:\n' + own.map(s => '- ' + [s.name, s.url, s.covers].filter(Boolean).join(', ')).join('\n') + '\n\n' : '') +
      blank.map(q => '- ' + q.id + ': ' + q.text + (q.unit ? ' (' + q.unit + ')' : '') +
        (q.sources.length ? '. Try: ' + q.sources.map(id => sourceById[id]).map(s => s.name + (s.url ? ' ' + s.url : '')).join('; ') : '')).join('\n') +
      '\n\nAnswer with this JSON and nothing else, one entry for each figure, the id exactly as given above:\n' +
      '{"answers": [{"id": "population", "value": "413,794", "year": "2024", "source": "US Census ACS, https://data.census.gov"}]}';
  }
  function draftFill() {
    const text = $('draftreply').value, start = text.indexOf('{'), end = text.lastIndexOf('}');
    let answers;
    try { answers = JSON.parse(text.slice(start, end + 1)).answers; } catch (e) { answers = null; }
    if (!Array.isArray(answers)) { say('That answer holds no list of figures. Copy the AI\'s whole answer, with the { and }, and paste it again.'); return; }
    const done = { filled: 0, kept: 0 };
    answers.forEach(a => { const r = fillBlank(a.id, a.value, '', DATA.lookup.draft.mark + ([a.year, a.source].filter(Boolean).join(', ') || 'no source given'), 'draft'); if (r) done[r]++; });
    drawFacts(); changed();
    say('Filled ' + done.filled + ' figures from the AI\'s draft' + (done.kept ? '; kept ' + done.kept + ' you already had' : '') + '. Each is marked "' + DATA.lookup.draft.mark.trim() + '": check them before you rely on them.');
  }
  if (DATA.lookup) {
    $('lookup').addEventListener('click', lookup);
    $('draft').addEventListener('click', () => { navigator.clipboard.writeText(draftRequest()); $('draftbox').open = true; say('The request is copied. Paste it into any AI assistant, then paste its answer below.'); });
    $('draftfill').addEventListener('click', draftFill);
  }
  $('addsource').addEventListener('click', () => { state.sources.push({ name: '', url: '', covers: '' }); drawSources(); });
  const copied = () => navigator.clipboard.writeText($('prompt').textContent);
  $('copy').addEventListener('click', () => copied().then(() => { $('runstatus').textContent = 'The prompt and data are copied. Paste them into any AI assistant.'; }));
  $('save2').addEventListener('click', () => $('save').click());
  document.querySelectorAll('.runai').forEach(b => b.addEventListener('click', () => {
    copied().then(() => { $('runstatus').textContent = 'Copied. In the new tab, paste (Ctrl+V, or Cmd+V on a Mac) and send.'; },
                  () => { $('runstatus').textContent = 'The browser did not let the page copy. Select the prompt above, copy it, and paste it in the new tab.'; });
    window.open(b.dataset.url, '_blank', 'noopener');
  }));
  // The country as its ISO 3166-1 two-letter code (Bill, 2026-12-08). A code typed as such is kept; a name is matched against
  // the English names the browser itself holds for every code, so no list is kept here. A name not matched stays as typed.
  function isoCode(text) {
    const plain = t => String(t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim().toLowerCase().replace(/^the\s+/, '').replace(/[^a-z]+/g, ' ').trim();
    const want = plain(text);
    if (/^[a-z]{2}$/.test(want)) return want;
    if (!isoCode.names) {
      isoCode.names = {};
      const dn = new Intl.DisplayNames(['en'], { type: 'region' }), A = 65;
      for (let i = 0; i < 26; i++) for (let j = 0; j < 26; j++) {
        const code = String.fromCharCode(A + i, A + j);
        let name; try { name = dn.of(code); } catch (e) { continue; }
        // A retired or reserved code (BU for Burma, DD for East Germany, UK) is skipped: the browser maps it to the current one.
        if (!name || name === code || new Intl.Locale('und', { region: code }).region !== code) continue;
        [name, name.replace(/\s*\(.*\)/, '')].map(plain).forEach(n => { if (!(n in isoCode.names)) isoCode.names[n] = code.toLowerCase(); });
      }
      Object.assign(isoCode.names, { 'usa': 'us', 'united states of america': 'us', 'uk': 'gb', 'great britain': 'gb', 'england': 'gb',
        'scotland': 'gb', 'wales': 'gb', 'ivory coast': 'ci', 'democratic republic of the congo': 'cd', 'dr congo': 'cd', 'drc': 'cd',
        'republic of the congo': 'cg', 'congo': 'cg', 'czech republic': 'cz', 'turkey': 'tr', 'swaziland': 'sz', 'cape verde': 'cv',
        'burma': 'mm', 'east timor': 'tl', 'north korea': 'kp', 'south korea': 'kr', 'korea': 'kr', 'russia': 'ru', 'vietnam': 'vn',
        'laos': 'la', 'syria': 'sy', 'iran': 'ir', 'tanzania': 'tz', 'bolivia': 'bo', 'venezuela': 've', 'palestine': 'ps',
        'macedonia': 'mk', 'holland': 'nl', 'the netherlands': 'nl', 'uae': 'ae', 'hong kong': 'hk', 'macau': 'mo' });
    }
    return isoCode.names[want] || text;
  }
  // Saved and printed files are named country_state_city_yyyy_mm_dd (Bill, 2026-12-08), the same rule as PersonalizeTransit.com.
  // A US state (by code or name) makes the country "us"; any other text in that box is the country.
  // The place as [country, state, city], each a lowercase slug: the file name and the sources database key use the same rule.
  const CA_PROV = { ab: 'Alberta', bc: 'British Columbia', mb: 'Manitoba', nb: 'New Brunswick', nl: 'Newfoundland and Labrador',
    ns: 'Nova Scotia', nt: 'Northwest Territories', nu: 'Nunavut', on: 'Ontario', pe: 'Prince Edward Island', qc: 'Quebec',
    sk: 'Saskatchewan', yt: 'Yukon' };
  function placeParts() {
    const p = state.place, slug = t => String(t || '').trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
    const st = Object.entries((DATA.lookup || {}).states || {}).find(([code, s]) => slug(code) === slug(p.state) || slug(s.name) === slug(p.state));
    // A Canadian province (by code or name) makes the country "ca", as on PersonalizeTransit.com.
    const prov = Object.entries(CA_PROV).find(([code, name]) => slug(code) === slug(p.state) || slug(name) === slug(p.state));
    return (st ? ['us', st[0], p.city] : prov ? ['ca', prov[0], p.city] : [isoCode(p.country || p.state), '', p.city]).map(slug).filter(Boolean);
  }
  function fileName(ext) {
    const d = new Date(), date = [d.getFullYear(), String(d.getMonth() + 1).padStart(2, '0'), String(d.getDate()).padStart(2, '0')].join('_');
    const parts = placeParts();
    return (parts.length ? parts : [DATA.kind]).concat(date).join('_') + ext;
  }
  $('save').addEventListener('click', () => {
    const a = el('a', { href: URL.createObjectURL(new Blob([JSON.stringify(bundle(), null, 1)], { type: 'application/json' })), download: fileName('.json') });
    a.click();
  });
  // A browser names a printed PDF from the page title, so the title carries the file name while printing.
  let titleBeforePrint = '';
  window.addEventListener('beforeprint', () => { titleBeforePrint = document.title; document.title = fileName(''); $('moredetails').open = true; });
  window.addEventListener('afterprint', () => { if (titleBeforePrint) document.title = titleBeforePrint; });
  $('print').addEventListener('click', () => window.print());
  $('load').addEventListener('change', e => {
    const file = e.target.files[0];
    if (!file) return;
    file.text().then(text => {
      const b = JSON.parse(text);
      if (b.kind !== DATA.kind) { alert('This is not an answers file from this questionnaire.'); return; }
      state = Object.assign(blank(), { place: b.data.place || {}, who: b.data.who || '', sources: b.data.sources || [],
                                       sliver: String(b.data.sliver_percent), ret: String(b.data.return_percent) });
      b.data.answers.forEach(a => { state.answers[a.id] = { value: a.value, source: a.source, kind: a.kind || 'yours' }; });
      show(); changed();
    });
  });
  $('clear').addEventListener('click', () => {
    if (!confirm('Clear everything typed on this page?')) return;
    state = blank();
    localStorage.removeItem(KEY); show();
  });

  const saved = localStorage.getItem(KEY);
  if (saved) state = Object.assign(blank(), JSON.parse(saved));
  show();
})();
