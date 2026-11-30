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

  function drawFacts() {
    const box = $('facts');
    box.textContent = '';
    let sector = '';
    DATA.questions.forEach(q => {
      if (q.sector !== sector) { sector = q.sector; box.append(el('h3', {}, [sector])); }
      const a = state.answers[q.id] || {};
      const input = (field, label, cls) => {
        const i = el('input', { 'aria-label': q.text + ': ' + label, placeholder: label, class: cls });
        i.value = a[field] || '';
        i.addEventListener('input', () => {
          state.answers[q.id] = Object.assign(state.answers[q.id] || {}, { [field]: i.value });
          changed();
        });
        return i;
      };
      const hints = q.sources.map(id => sourceById[id]).map(s => s.url ? el('a', { href: s.url, target: '_blank', rel: 'noopener' }, [s.name]) : s.name);
      const hint = el('small', {}, hints.length ? ['Look it up: '] : []);
      hints.forEach((h, n) => { if (n) hint.append(' · '); hint.append(h); });
      box.append(el('div', { class: 'fact' }, [
        el('strong', {}, [q.text + (q.unit ? ' (' + q.unit + ')' : '')]),
        el('div', { class: 'factrow' }, [input('value', 'Figure', 'v'), input('year', 'Year', 'y'), input('source', 'Where it comes from: name or web address', 's')]),
        hint
      ]));
    });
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
    const base = DATA.fund.inputs.reduce((sum, id) => sum + (num((state.answers[id] || {}).value) || 0), 0);
    const pct = num(state.sliver), r = num(state.ret) / 100;
    if (!base || !pct) return '';
    const yearly = base * pct / 100;
    const at = n => r ? yearly * (Math.pow(1 + r, n) - 1) / r : yearly * n;
    const lines = DATA.fund.years.map(n => 'After ' + n + ' years: a fund of ' + money(at(n)) + ', earning ' + money(at(n) * r) + ' a year.');
    return DATA.fund.base_label + ': ' + money(base) + ' a year. A ' + pct + '% sliver is ' + money(yearly) + ' a year. Saved every year, earning ' + num(state.ret) + '% a year, principal never spent.\n' + lines.join('\n');
  }

  function prompt() {
    let open = DATA.open;
    DATA.place.forEach(p => { open = open.replace(p.token, state.place[p.id] || p.token); });
    const sectors = [...new Set(DATA.questions.map(q => q.sector))];
    const has = q => (state.answers[q.id] || {}).value;
    const bySector = (keep, line) => sectors.map(s => {
      const rows = DATA.questions.filter(q => q.sector === s && keep(q)).map(line);
      return rows.length ? s.toUpperCase() + '\n' + rows.join('\n') : '';
    }).filter(Boolean);
    const known = bySector(has, q => {
      const a = state.answers[q.id];
      return '- ' + q.text + ': ' + a.value + (q.unit ? ' ' + q.unit : '') + (a.year ? ' (' + a.year + ')' : '') + (a.source ? '. Source: ' + a.source : '. No source given');
    });
    const asked = bySector(q => !has(q), q => '- ' + q.text + (q.unit ? ' (' + q.unit + ')' : ''));
    const listed = DATA.sources.map(s => '- ' + s.name + (s.url ? ': ' + s.url : ''));
    const mine = state.sources.filter(s => s.name).map(s => '- ' + s.name + (s.url ? ': ' + s.url : '') + (s.covers ? ' (' + s.covers + ')' : ''));
    const parts = [open];
    if (known.length) parts.push('What we already know. Check each figure, and say where you find a different one:\n\n' + known.join('\n\n'));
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
    results();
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
             data: { place: state.place, who: state.who, sliver_percent: num(state.sliver), return_percent: num(state.ret), fund: fund(),
                     answers: answers, sources: state.sources.filter(s => s.name) } };
  }

  DATA.place.map(p => p.id).concat(['who', 'sliver', 'return']).forEach(id => $(id).addEventListener('input', changed));
  $('addsource').addEventListener('click', () => { state.sources.push({ name: '', url: '', covers: '' }); drawSources(); });
  $('copy').addEventListener('click', () => navigator.clipboard.writeText($('prompt').textContent));
  $('save').addEventListener('click', () => {
    const where = DATA.place.map(p => state.place[p.id]).filter(Boolean).join('-') || 'answers';
    const name = DATA.kind + '-' + where.toLowerCase().replace(/[^a-z0-9]+/g, '-') + '.json';
    const a = el('a', { href: URL.createObjectURL(new Blob([JSON.stringify(bundle(), null, 1)], { type: 'application/json' })), download: name });
    a.click();
  });
  $('load').addEventListener('change', e => {
    const file = e.target.files[0];
    if (!file) return;
    file.text().then(text => {
      const b = JSON.parse(text);
      if (b.kind !== DATA.kind) { alert('This is not an answers file from this questionnaire.'); return; }
      state = Object.assign(blank(), { place: b.data.place || {}, who: b.data.who || '', sources: b.data.sources || [],
                                       sliver: String(b.data.sliver_percent), ret: String(b.data.return_percent) });
      b.data.answers.forEach(a => { state.answers[a.id] = { value: a.value, year: a.year, source: a.source }; });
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
