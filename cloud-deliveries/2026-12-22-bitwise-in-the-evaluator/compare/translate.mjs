// Translates a record with the names of the edition (the k-th value formed is ["formed",k], no look-up)
// into the record that the rule of the base evaluator gives (equal contents share one name, member `interned`).
// One pass in the order of the record; it needs the record and the document, no evaluator.
// Usage: node translate.mjs START.json < RECORD > RECORD, or import { translate }.

// JSON with every scalar kept as its own text, so that no number and no spelling can change.
export function parse(s, start = 0, whole = true) {
  let i = start;
  const bad = () => { throw new Error('JSON at ' + i + ': ' + s.slice(i, i + 30)); };
  const text = () => { const b = i++; while (s[i] !== '"') { if (i >= s.length) bad(); i += s[i] === '\\' ? 2 : 1; } return s.slice(b, ++i); };
  const ws = () => { while (s[i] === ' ' || s[i] === '\n' || s[i] === '\r' || s[i] === '\t') i++; };
  const val = () => {
    ws(); const c = s[i];
    if (c === '"') return text();
    if (c === '[') { const a = []; i++; ws(); if (s[i] === ']') { i++; return a; } for (;;) { a.push(val()); ws(); const d = s[i++]; if (d === ']') return a; if (d !== ',') bad(); } }
    if (c === '{') { const m = new Map(); i++; ws(); if (s[i] === '}') { i++; return m; }
      for (;;) { ws(); if (s[i] !== '"') bad(); const k = text(); ws(); if (s[i++] !== ':' || m.has(k)) bad(); m.set(k, val()); ws(); const d = s[i++]; if (d === '}') return m; if (d !== ',') bad(); } }
    const b = i; while (i < s.length && !',]} \n\r\t'.includes(s[i])) i++; const t = s.slice(b, i);
    if (!/^(0|[1-9][0-9]*|true|false|null)$/.test(t)) bad(); return t;
  };
  const v = val(); if (whole) { ws(); if (i !== s.length) bad(); } return v;
}
export const ser = v => typeof v === 'string' ? v : Array.isArray(v) ? '[' + v.map(ser).join(',') + ']'
  : '{' + [...v].sort((x, y) => x[0] < y[0] ? -1 : 1).map(([k, x]) => k + ':' + ser(x)).join(',') + '}';   // the names of members are ASCII
const g = (m, k) => m.get('"' + k + '"');

const ZERO = '["canonical","natural-zero"]';
const naturalKey = d => 'n' + d, tupleKey = slots => 't' + slots.join(','), caseKey = (c, j, p) => 'c' + c + ',' + j + ',' + p;

// The contents that the base evaluator holds at entry, with their names (`starting_b8` in program.ml):
// every number of the pool, and the tuples and cases reached from the offered value, the literals and builtin_pool.
export function installed(doc) {
  const pool = new Map([...g(doc, 'pool')]), table = new Map(), done = new Map();
  const install = label => {
    if (done.has(label)) return done.get(label);
    const e = pool.get(label); let name = label;
    if (typeof e === 'string' || e[0] === '"natural"') {
      const d = typeof e === 'string' ? e : BigInt('0b' + [...e[2].slice(1, -1)].reverse().join('')).toString();
      if (d === '0') name = ZERO; table.set(naturalKey(d), name);
    } else if (e[0] === '"tuple"') table.set(tupleKey(e[1].map(install)), name);
    else table.set(caseKey(e[1], e[3], install(e[4])), name);
    done.set(label, name); return name;
  };
  for (const [l, e] of pool) if (typeof e === 'string' || e[0] === '"natural"') install(l);
  for (const h of g(doc, 'offered')) install(g(doc, 'admissions').get(h));
  for (const d of g(g(doc, 'program'), 'definitions').values()) for (const n of g(d, 'sites').values()) if (n[0] === '"literal"') install(n[1]);
  g(doc, 'builtin_pool').forEach(install);
  const empty = tupleKey([]); if (!table.has(empty)) table.set(empty, '["builtin","empty-tuple"]');
  const none = caseKey('"option"', '0', table.get(empty)); if (!table.has(none)) table.set(none, '["builtin","none"]');
  return table;
}

// A list ["formed",n] is a name, except as the pair of a choice that is called "formed".
const NAME = /(?<!"choice":)\["formed",([0-9]+)\]/g;

export function translate(record, startText) {
  if (!record || record.includes('"kind":"pre-entry"')) return record;
  const table = installed(parse(startText)), old = [null]; let counter = 0;
  const rename = t => t.replace(NAME, (_, k) => { if (old[k] === undefined) throw new Error('a name before its value: ' + k); return old[k]; });
  return record.split('\n').map(line => {
    const at = line.indexOf('"publication":{');
    if (at < 0) return rename(line);
    const pub = parse(line, at + 14, false), before = ser(pub);
    let key; const slots = g(pub, 'slots')?.map(x => rename(ser(x)));
    if (g(pub, 'natural_stages') || g(pub, 'slot_origins')) throw new Error('a division: not translated');
    if (g(pub, 'binary_digits')) key = naturalKey(g(pub, 'natural'));
    else if (g(pub, 'arity')) key = naturalKey(g(pub, 'arity'));                                  // length of a tuple
    else if (g(pub, 'header')) { const h = g(pub, 'header'); key = g(h, 'kind') === '"tuple"' ? tupleKey(slots) : caseKey(g(h, 'choice'), g(h, 'alternative'), slots[0]); }
    else return rename(line);                                                                      // entry, call, read, get, wrong kind
    const fresh = ser(g(pub, 'reference')); if (fresh !== `["formed",${old.length}]`) throw new Error('expected value ' + old.length + ', found ' + fresh);
    const hit = table.has(key); if (!hit) table.set(key, `["formed",${++counter}]`);
    old.push(table.get(key));
    const withPhase = m => ser(new Map([...m, ['"phase"', '"Stage"']])), after = new Map([...pub, ['"interned"', String(hit)]]);
    const two = [[withPhase(pub), withPhase(after)], [before, ser(after)]];
    for (const [a, b] of two) { const p = line.split(a); if (p.length !== 2) throw new Error('Stage and publication not found once'); line = p.join(b); }
    return rename(line);
  }).join('\n');
}

if (process.argv[1]?.endsWith('translate.mjs')) {
  const fs = await import('node:fs');
  process.stdout.write(translate(fs.readFileSync(0, 'utf8'), fs.readFileSync(process.argv[2], 'utf8')));
}
