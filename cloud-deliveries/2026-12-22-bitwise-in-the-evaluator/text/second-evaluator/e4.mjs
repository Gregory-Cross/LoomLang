// A second evaluator for the edition E4 (profile a4-pair), written from EDITION.md,
// MEMBERS.md and the E3 edition alone, before the author's program was opened.
// The third text changes one line: the ranges of the emission of `mul` (T10).
// Usage: node e4.mjs <ordinary|linked-exact> < start.json      (one start)
//        node e4.mjs --serve   : each input line `<observer>\t<start>`,
//                                each answer `<exit> <byte length>\n<bytes>`
// Exit 0: complete records. Exit 2: no records (document fault, several grounds, screen).
import fs from 'node:fs';

// ---------------------------------------------------------------- JSON
export function parse(s) {
  let i = 0;
  const bad = m => { throw new Doc('json: ' + m + ' at ' + i); };
  function ws() { while (i < s.length && ' \n\t\r'.includes(s[i])) i++; }
  function val() {
    ws(); const c = s[i];
    if (c === '{') {
      const m = new Map(); i++; ws();
      if (s[i] === '}') { i++; return m; }
      for (;;) {
        ws(); if (s[i] !== '"') bad('name'); const k = str(); ws();
        if (s[i++] !== ':') bad('colon');
        if (m.has(k)) bad('repeated name'); m.set(k, val()); ws();
        if (s[i] === ',') { i++; continue; } if (s[i] === '}') { i++; return m; } bad('object');
      }
    }
    if (c === '[') {
      const a = []; i++; ws(); if (s[i] === ']') { i++; return a; }
      for (;;) { a.push(val()); ws(); if (s[i] === ',') { i++; continue; } if (s[i] === ']') { i++; return a; } bad('array'); }
    }
    if (c === '"') return str();
    if (s.startsWith('null', i)) { i += 4; return null; }
    const m = /^(0|[1-9][0-9]*)/.exec(s.slice(i, i + 40));
    if (!m) bad('value');
    let j = i; while (j < s.length && s[j] >= '0' && s[j] <= '9') j++;
    const n = BigInt(s.slice(i, j)); if (s[i] === '0' && j > i + 1) bad('numeral'); i = j; return n;
  }
  function str() { const j = s.indexOf('"', i + 1); if (j < 0) bad('text'); const t = s.slice(i + 1, j); if (t.includes('\\')) bad('escape'); i = j + 1; return t; }
  const v = val(); ws(); if (i !== s.length) bad('trailing'); return v;
}
const enc = new TextEncoder();
const byBytes = (a, b) => Buffer.compare(enc.encode(a), enc.encode(b));
const q = t => '"' + t.replace(/["\\]/g, '\\$&') + '"';
export function ser(v) {
  if (v === null) return 'null';
  switch (typeof v) {
    case 'string': return q(v);
    case 'number': case 'bigint': case 'boolean': return String(v);
  }
  if (Array.isArray(v)) return '[' + v.map(ser).join(',') + ']';
  const e = v instanceof Map ? [...v] : Object.entries(v).filter(x => x[1] !== undefined);
  e.sort((a, b) => byBytes(a[0], b[0]));
  return '{' + e.map(([k, x]) => q(k) + ':' + ser(x)).join(',') + '}';
}

class Doc extends Error {}
const need = (c, m) => { if (!c) throw new Doc(m); };

// ---------------------------------------------------------------- arithmetic
const big = BigInt;
const max = (a, b) => a > b ? a : b, min = (a, b) => a < b ? a : b;
export function bits(x) { if (x === 0n) return 1n; const h = x.toString(16); return big((h.length - 1) * 4 + parseInt(h[0], 16).toString(2).length); }
const cut = x => x > 0n ? x : 0n;
const NEW = ['mul', 'divmod', 'shl', 'shr', 'and', 'or', 'xor'], OLD = ['add', 'sub', 'compare'];
const EXPR = { add: 'bits(left+right)', sub: 'bits(max(left-right,0))', mul: 'bits(left*right)', divmod: '3+bits(quotient)+bits(remainder)', shl: 'bits(left<<right)', shr: 'bits(left>>right)', and: 'bits(left&right)', or: 'bits(left|right)', xor: 'bits(left^right)' };
const SOURCE = { add: 'constructed-sum', sub: 'constructed-difference', compare: 'order-case', mul: 'constructed-product', divmod: 'formed-tuple', shl: 'constructed-shift', shr: 'constructed-shift', and: 'constructed-bits', or: 'constructed-bits', xor: 'constructed-bits' };
const ZERO = ['canonical', 'natural-zero'];

// ---------------------------------------------------------------- the document
function load(doc) {
  const g = (m, k) => { need(m instanceof Map && m.has(k), 'missing ' + k); return m.get(k); };
  const ctx = g(doc, 'context'), prof = g(g(ctx, 'descriptors'), 'profile');
  need(prof === 'a4-pair', 'profile');
  const pool = g(doc, 'pool'), vals = new Map();
  const get = (l, open = []) => {
    if (vals.has(l)) return vals.get(l);
    need(pool.has(l) && !open.includes(l), 'pool'); const e = pool.get(l), o = [...open, l]; let v;
    if (typeof e === 'bigint') v = { k: 'natural', v: e };
    else if (e[0] === 'natural') {
      need(e.length === 3 && /^[01]+$/.test(e[2]) && big(e[2].length) === e[1] && (e[2].length === 1 || e[2].at(-1) === '1'), 'natural');
      v = { k: 'natural', v: big('0b' + [...e[2]].reverse().join('')) };
    } else if (e[0] === 'tuple') v = { k: 'tuple', f: e[1].map(x => get(x, o)) };
    else if (e[0] === 'case') v = { k: 'case', c: e[1], n: e[2], j: e[3], p: get(e[4], o) };
    else need(false, 'pool form');
    v.label = l; v.ref = v.k === 'natural' && v.v === 0n ? ZERO : l; vals.set(l, v); return v;
  };
  const seen = new Map();
  for (const l of pool.keys()) {
    const v = get(l);
    const key = v.k === 'natural' ? 'n' + v.v : v.k === 'tuple' ? 't' + ser(v.f.map(x => x.label)) : 'c' + ser([v.c, v.n, v.j, v.p.label]);
    need(!seen.has(key), 'pool content twice'); seen.set(key, l);
  }
  const offered = g(doc, 'offered'), adm = g(doc, 'admissions'), prog = g(doc, 'program'), defs = g(prog, 'definitions');
  need(offered.length === 1, 'offered');
  const decl = g(doc, 'declarations'); const declared = decl instanceof Map ? [...decl] : decl;
  const builtinPool = g(doc, 'builtin_pool'); builtinPool.forEach(l => need(pool.has(l), 'builtin_pool'));
  const D = new Map();
  for (const [name, d] of defs) {
    const sites = g(d, 'sites'), pars = g(d, 'parameters');
    need(name !== '' && !name.includes('.') && pars.length >= 1 && new Set(pars).size === pars.length && !pars.includes('entry') && !sites.has('entry'), 'names');
    pars.forEach(p => need(!sites.has(p) && p !== '' && !p.includes('.'), 'parameter'));
    D.set(name, { name, pars, sites, root: d.get('root'), rules: d.get('rules') });
    need(d.has('root') !== d.has('rules'), 'root or rules');
  }
  const entry = g(prog, 'entry'); need(D.has(entry) && D.get(entry).pars.length === 1 && D.get(entry).root !== undefined, 'entry');
  const literals = [];
  const heads = r => { const out = []; const go = (p, pos, dep) => { out.push({ p, pos, dep }); if (p[0] === 'con') { need(p[3].length <= 1, 'pattern'); p[3].forEach(x => go(x, pos, dep + 1)); } }; r.get('patterns').forEach((p, i) => go(p, i + 1, 0)); return out; };
  for (const d of D.values()) {
    const used = new Set();
    const walk = (o, scope) => {
      need(d.sites.has(o) && !used.has(o), 'tree ' + o); used.add(o); const n = d.sites.get(o);
      switch (n[0]) {
        case 'local': need(scope.filter(b => b === n[1]).length === 1, 'local ' + n[1]); break;
        case 'literal': need(pool.has(n[1]), 'literal'); literals.push([d.name, o, n[1]]); break;
        case 'let': walk(n[1], scope); walk(n[2], [...scope, d.name + '.' + o]); break;
        case 'call': need(D.has(n[1]) && n[2].length >= 1 && D.get(n[1]).pars.length === n[2].length, 'call'); n[2].forEach(c => walk(c, scope)); break;
        case 'tuple': n[1].forEach(c => walk(c, scope)); break;
        case 'case': walk(n[3], scope); break;
        case 'case_of': walk(n[1], scope); n[3].forEach(([, b], i) => walk(b, [...scope, `${d.name}.${o}.b${i}`])); if (n[4] !== null) walk(n[4], scope); break;
        case 'prim': need(OLD.includes(n[1]) || NEW.includes(n[1]), 'operation'); need(n[2].length === 2, 'operands'); walk(n[2][0], scope); if (n[2][1] !== n[2][0]) walk(n[2][1], scope); break;
        case 'length': walk(n[1], scope); break;
        case 'get': walk(n[1], scope); walk(n[2], scope); break;
        default: need(false, 'node');
      }
    };
    if (d.root !== undefined) walk(d.root, d.pars.map(p => d.name + '.' + p));
    else d.rules.forEach((r, i) => walk(r.get('body'), [...new Set(heads(r).filter(h => h.p[0] === 'var').map(h => `${d.name}.r${i}.${h.p[1]}`))]));
    need(used.size === d.sites.size, 'disconnected site');
  }
  const sel = g(doc, 'selection'); need(sel.length === 3 && typeof sel[2] === 'bigint', 'selection');
  const sch = g(ctx, 'schedule'); let stopAt = null;
  if (sch !== 'no-external-interruption') {
    need(sch instanceof Map && sch.size === 3, 'schedule'); const [d, o, v] = g(sch, 'selection');
    need(['before-quote', 'hold', 'commit'].includes(g(sch, 'after')) && v > 0n && D.has(d), 'schedule');
    need(o === 'entry' ? d === entry : D.get(d).sites.has(o) && !['let', 'case_of'].includes(D.get(d).sites.get(o)[0]), 'schedule target');
    stopAt = { site: d + '\0' + o, visit: v, after: sch.get('after'), cause: g(sch, 'cause') };
  }
  return { doc, ctx, pool, vals, get, offered, adm, D, entry, declared, builtinPool, literals, heads, sel, stopAt, grant: g(doc, 'grant') };
}

// ---------------------------------------------------------------- E3-d
function grounds(L, linked) {
  const out = [], add = (category, cause, locus, extra = {}) => out.push({ category, cause, detail: cause, locus, phase: 'pre-entry', subject: { kind: 'program', program: L.ctx.get('program') }, ...extra });
  if (!L.grant.has('W') || !L.grant.has('C')) add('configuration', 'missing-required-grant', { kind: 'export', export: L.ctx.get('export') });
  if (linked) {
    const [d, o, v] = L.sel, loc = { kind: 'selection', selection: L.sel }, def = L.D.get(d);
    if (v === 0n) add('configuration', 'visit-zero', loc);
    if (!def || !(o === 'entry' || def.sites.has(o))) add('configuration', 'unknown-occurrence', loc);
    else if (o === 'entry' ? d !== L.entry : ['let', 'case_of'].includes(def.sites.get(o)[0])) add('admission', 'structural-selection', loc);
  }
  if (!L.adm.has(L.offered[0])) add('admission', 'unadmitted-handle', { kind: 'handle', admission_map: L.ctx.get('admission_map'), offered: L.offered });
  const built = [['option', 2n], ['order', 3n], ['truth', 2n]], known = new Map(built), bad = new Set(), seen = new Set();
  L.declared.forEach(([c, n], i) => {
    const loc = { kind: 'declaration', declaration_position: i };
    if (built.some(b => b[0] === c)) { add('admission', 'built-in-choice-redeclared', loc, { choice: c }); bad.add(c); }
    else if (seen.has(c)) { add('admission', 'duplicate-choice-declaration', loc, { choice: c }); bad.add(c); }
    else known.set(c, n); seen.add(c);
  });
  const res = c => bad.has(c) ? { ambiguous: true } : known.has(c) ? { n: known.get(c) } : null;
  const root = (label, locus) => {
    const go = (v, path) => {
      path = [...path, v.label];
      if (v.k === 'tuple') v.f.forEach(x => go(x, path));
      else if (v.k === 'case') {
        const r = res(v.c), ex = { alternative: v.j, catalogue_reference: v.label, choice: v.c, count: v.n, path };
        if (!r || (!r.ambiguous && r.n !== v.n)) add('admission', 'choice-descriptor-outside-program', locus, ex);
        if (v.j >= v.n) add('admission', 'root-case-number-out-of-range', locus, ex);
        go(v.p, path);
      }
    };
    go(L.get(label), []);
  };
  if (L.adm.has(L.offered[0])) root(L.adm.get(L.offered[0]), { kind: 'input', handle: L.offered[0], reference: L.adm.get(L.offered[0]) });
  for (const [d, o, l] of L.literals) root(l, { kind: 'literal', definition: d, occurrence: o, reference: l, site: d + '.' + o });
  for (const l of L.builtinPool) root(l, { kind: 'builtin', reference: l });
  for (const d of L.D.values()) {
    for (const [o, n] of d.sites) {
      if (n[0] === 'case') {
        const r = res(n[1]), loc = { kind: 'constructor', definition: d.name, occurrence: o };
        if (!r) add('admission', 'undeclared-choice', loc, { choice: n[1], alternative: n[2] });
        else if (!r.ambiguous && n[2] >= r.n) add('admission', 'case-number-out-of-range', loc, { choice: n[1], alternative: n[2], count: r.n });
      } else if (n[0] === 'case_of') {
        const r = res(n[2]), loc = { kind: 'occurrence', definition: d.name, occurrence: o }, had = new Set();
        if (!r) add('admission', 'undeclared-analysis-choice', loc, { choice: n[2] });
        n[3].forEach(([j], i) => {
          const ex = { choice: n[2], position: i, alternative: j, count: r && !r.ambiguous ? r.n : undefined };
          if (had.has(j)) add('admission', 'duplicate-branch-number', loc, ex); had.add(j);
          if (r && !r.ambiguous && j >= r.n) add('admission', 'branch-number-out-of-range', loc, ex);
        });
        if (r && !r.ambiguous && n[4] === null && big([...had].filter(j => j < r.n).length) < r.n) add('admission', 'incomplete-case-coverage', loc);
      }
    }
    if (d.rules) {
      if (!d.rules.length) add('admission', 'empty-rule-definition', { kind: 'definition', definition: d.name });
      d.rules.forEach((r, i) => {
        const loc = { kind: 'rule-head', definition: d.name, rule: i }, vars = new Set(), np = r.get('patterns').length;
        if (np !== d.pars.length) add('admission', 'rule-head-arity', loc, { expected: d.pars.length, observed: np });
        for (const { p, pos, dep } of L.heads(r)) {
          const at = { ...loc, parameter_position: pos, payload_depth: dep };
          if (p[0] === 'var') { if (vars.has(p[1])) add('admission', 'duplicate-pattern-variable', at, { variable: p[1] }); vars.add(p[1]); continue; }
          const c = res(p[1]);
          if (!c) add('admission', 'undeclared-pattern-choice', at, { choice: p[1] });
          else if (!c.ambiguous && p[2] >= c.n) add('admission', 'pattern-alternative-out-of-range', at, { choice: p[1], alternative: p[2], count: c.n });
        }
      });
    }
  }
  return { out, known };
}
const allVars = r => r.get('patterns').every(p => p[0] === 'var');
function screen(L) {           // B14: an operand that ends in an analysis
  const todo = [L.entry], seen = new Set(todo); let hit = false;
  while (todo.length) {
    const d = L.D.get(todo.pop());
    const bare = o => { let n = d.sites.get(o); while (n[0] === 'let') n = d.sites.get(n[2]); return n[0] === 'case_of'; };
    const walk = o => {
      const n = d.sites.get(o);
      switch (n[0]) {
        case 'let': walk(n[1]); walk(n[2]); break;
        case 'call': if (!seen.has(n[1])) { seen.add(n[1]); todo.push(n[1]); } n[2].forEach(walk); break;
        case 'tuple': n[1].forEach(walk); break; case 'case': walk(n[3]); break;
        case 'case_of': walk(n[1]); n[3].forEach(b => walk(b[1])); if (n[4] !== null) walk(n[4]); break;
        case 'prim': n[2].forEach(c => { hit ||= bare(c); walk(c); }); break;
        case 'length': hit ||= bare(n[1]); walk(n[1]); break;
        case 'get': hit ||= bare(n[1]) || bare(n[2]); walk(n[1]); walk(n[2]); break;
      }
    };
    if (d.root !== undefined) walk(d.root);
    else for (const r of d.rules) { walk(r.get('body')); if (allVars(r)) break; }
  }
  return hit;
}

// ---------------------------------------------------------------- the row of a binary operation
const range = (position, first, last, sweep) => ({ position, first, last, sweep });
const set = (...m) => ({ kind: 'set', members: [...new Set(m)].sort((x, y) => x < y ? -1 : 1) });
const iv = (lower, upper) => ({ kind: 'interval', lower, upper });
// Everything the quote may know: headers (and W for shl). `size()` and `emit()` read digits.
export function row(op, x, y, W) {
  const a = bits(x.v), b = bits(y.v), m = max(a, b), X = x.v, Y = y.v, alpha = a + b;
  const p0 = bits(2n * (a + b + 2n)), col = [range(1, 0n, a - 1n, 'column'), range(2, 0n, b - 1n, 'column')];
  const mk = (R, T, gamma, p, rest) => ({ op, a, b, m, alpha, R, T, gamma, p, w: alpha + R + T + gamma, ...rest });
  const num = (v, emit, sizeRanges) => ({ value: v, c: bits(v), emit, sizeRanges });
  switch (op) {
    case 'add': return mk(m + 1n, 4n * p0, 2n * (m + 1n), p0, { name: 'add.natural', sized: true, S: a === b && a >= 2n ? set(a + 1n) : set(m, m + 1n), run: () => num(X + Y, col, col) });
    case 'sub': return mk(a, 4n * p0, 2n * (m + 1n), p0, { name: 'sub.natural', sized: true, S: a < b ? iv(1n, 1n) : a === b ? iv(1n, max(1n, a - 1n)) : a === b + 1n ? iv(1n, a) : set(a - 1n, a), run: () => num(cut(X - Y), col, col) });
    case 'compare': return mk(3n, 4n * p0, a === b ? 1n + 2n * m : 1n, p0, { name: 'compare', c: 2n });
    case 'mul': return mk(a + b, 8n * p0, 2n * (a * b + a + b), p0, { name: 'mul.natural', sized: true, S: min(a, b) === 1n ? set(1n, m) : set(a + b - 1n, a + b), run: () => { const c = bits(X * Y); return num(X * Y, [range(1, 0n, min(a, c) - 1n, 'column'), range(2, 0n, min(b, c) - 1n, 'column')], col); } });
    case 'divmod': {
      if (b === 1n && Y === 0n) return mk(3n, 0n, 1n, p0, { name: 'divmod.zero', c: 3n, zero: true });
      const K = max(1n, a - b + 1n), L = min(a, b);
      if (a < b) return mk(a + 4n, 8n * p0, 2n * (a + 4n), p0, { name: 'divmod.short', K, L, c: a + 4n, div: [0n, X], emit: [range(1, a - 1n, 0n, 'remainder-emission')] });
      const B = b + 1n, Q = X / Y, r = X % Y;
      const rs = [range(1, a - 1n, 0n, 'dividend'), range(2, b - 1n, 0n, 'compare')]; if (Q > 0n) rs.push(range(2, 0n, b - 1n, 'subtract'));
      return mk(a + 4n, B + 8n * p0, 2n * B + 2n * K * (3n * B + 1n) + 2n * b + 3n, p0, { name: 'divmod.funded', sized: true, K, L, S: b === 1n ? iv(a + 4n, a + 4n) : iv(5n, a + 4n), run: () => ({ div: [Q, r], c: 3n + bits(Q) + bits(r), emit: rs, sizeRanges: rs }) });
    }
    case 'shl': {
      if (b >= bits(W) + 2n) return { op, a, b, alpha, name: 'shl.natural', sized: true, certified: true, S: a >= 2n ? iv({ minus: 0n, plus: a, power: b - 1n }, { minus: 1n, plus: a, power: b }) : { kind: 'point-interval', point: 1n, lower: { minus: 0n, plus: 1n, power: b - 1n }, upper: { minus: 1n, plus: 1n, power: b } } };
      const U = (1n << b) - 1n, L = b === 1n ? 0n : 1n << (b - 1n), R = a + U, p = bits(2n * (R + 2n));
      const S = a >= 2n ? iv(a + L, a + U) : b === 1n ? iv(1n, 2n) : { kind: 'point-interval', point: 1n, lower: 1n + L, upper: 1n + U };
      const sr = [range(2, b - 1n, 0n, 'amount')]; if (a === 1n) sr.push(range(1, 0n, 0n, 'zero-test'));
      return mk(R, 4n * p, b + 1n + R, p, { name: 'shl.natural', sized: true, S, run: () => num(X << Y, X === 0n ? [] : [range(1, 0n, a - 1n, 'copy')], sr) });
    }
    case 'shr': {
      const far = b > bits(a), p = bits(2n * (a + 2n)), L = b === 1n ? 0n : 1n << (b - 1n), U = far ? 0n : (1n << b) - 1n;
      const R = far ? 1n : max(1n, a - L), S = far ? iv(1n, 1n) : iv(max(1n, a - U), max(1n, a - L));
      return mk(R, 4n * p, far ? 1n : b + R, p, { name: 'shr.natural', sized: true, far, S, run: () => num(Y >= a ? 0n : X >> Y, Y >= a ? [] : [range(1, Y, a - 1n, 'copy')], [range(2, b - 1n, 0n, 'amount')]) });
    }
    default: {
      const t = op === 'and' ? min(a, b) : m, S = op === 'and' ? (a === b ? set(a) : iv(1n, min(a, b))) : op === 'or' ? set(m) : a !== b ? set(m) : iv(1n, max(1n, a - 1n));
      return mk(t, 4n * p0, 2n * (m + 1n), p0, { name: op + '.natural', sized: true, S, run: () => {
        const v = op === 'and' ? X & Y : op === 'or' ? X | Y : X ^ Y, c = bits(v), sr = [], em = [];
        [a, b].forEach((w, i) => { const h = min(t, w); if (h >= c) sr.push(range(i + 1, h - 1n, c - 1n, 'column')); em.push(range(i + 1, 0n, min(c, w) - 1n, 'column')); });
        return { value: v, c, emit: em, sizeRanges: sr };
      } });
    }
  }
}
function image(S, C, cert) {
  const f = s => {
    if (typeof s === 'bigint') return cut(s - C);
    const pos = s.power > bits(s.minus + C) || (1n << s.power) + s.plus > s.minus + C;   // decided without forming a huge power
    return pos ? { minus: s.minus + C, plus: s.plus, power: s.power } : 0n;
  };
  if (S.kind === 'set') return set(...S.members.map(f));
  if (S.kind === 'interval') return iv(f(S.lower), f(S.upper));
  const point = f(S.point), lower = f(S.lower), upper = f(S.upper);
  return point === 0n && lower === 0n ? iv(0n, upper) : { kind: 'point-interval', point, lower, upper };
}
const sole = S => S.kind === 'set' ? (S.members.length === 1 ? S.members[0] : null) : S.kind === 'interval' && typeof S.lower === 'bigint' && S.lower === S.upper ? S.lower : null;

// ---------------------------------------------------------------- the run
class End { constructor(kind, x) { this.kind = kind; Object.assign(this, x); } }

export function evaluate(text, observer) {
  let L;
  try { L = load(parse(text)); } catch (e) { if (e instanceof Doc || e instanceof TypeError) return { code: 2, out: '', why: e.message }; throw e; }
  const linked = observer === 'linked-exact', base = { batch: L.doc.get('batch'), observer, start: L.doc.get('start') }, lines = [];
  const G = grounds(L, linked);
  if (G.out.length > 1) return { code: 2, out: '', why: 'grounds ' + G.out.length };
  if (G.out.length === 1) return { code: 0, out: ser({ ...base, kind: 'pre-entry', report: G.out[0] }) + '\n', why: G.out[0].cause };
  if (screen(L)) return { code: 2, out: '', why: 'screen' };

  // names
  const used = new Set(), use = v => { used.add(v); if (v.f) v.f.forEach(use); if (v.p) use(v.p); };
  const input = L.get(L.adm.get(L.offered[0])); use(input); L.literals.forEach(l => use(L.get(l[2]))); L.builtinPool.forEach(l => use(L.get(l)));
  let empty = [...used].find(v => v.k === 'tuple' && !v.f.length) ?? { k: 'tuple', f: [], ref: ['builtin', 'empty-tuple'] };
  const isEmpty = v => v.k === 'tuple' && !v.f.length;
  let none = [...used].find(v => v.k === 'case' && v.c === 'option' && v.n === 2n && v.j === 0n && isEmpty(v.p)) ?? { k: 'case', c: 'option', n: 2n, j: 0n, p: empty, ref: ['builtin', 'none'] };
  const zero = { k: 'natural', v: 0n, ref: ZERO };
  let formed = 0; const name = v => { v.ref = ['formed', ++formed]; return v; };

  const cov = new Map(); for (const d of L.D.values()) if (d.rules) cov.set(d.name, d.rules.some(allVars) ? 'all-variable-head' : 'coverage-unestablished');
  const sc = {
    admission: L.ctx.get('admission'), admission_map: L.ctx.get('admission_map'), admitted_input: input.ref, build: L.ctx.get('build'),
    canonical_zero: [...L.vals.values()].some(v => v.k === 'natural' && v.v === 0n) ? ZERO : undefined, choices: G.known, descriptors: L.ctx.get('descriptors'),
    entry: L.entry, export: L.ctx.get('export'), grant: L.grant, meaning_manifest: { head_coverage: cov, possible_effects: [...cov.values()].includes('coverage-unestablished') ? ['unmatched-call'] : [] },
    offered: L.offered, program: L.ctx.get('program'), schedule: L.ctx.get('schedule'), scope: L.ctx.get('scope'), selection: L.sel };
  let W = L.grant.get('W'), C = L.grant.get('C'), commits = 0, paid = [0n, 0n], latest = [0n, 0n], acts = 0; const initial = [W, C];
  const visits = new Map(), visit = (d, o) => { const k = d + '\0' + o, v = (visits.get(k) ?? 0) + 1; visits.set(k, v); return v; };
  const frames = [], analyses = []; let sample = null;
  const h = v => v.k === 'natural' ? bits(v.v) : 1n;
  const place = (d, o) => ({ definition: d, occurrence: o, site: d + '.' + o });
  const header = v => v.k === 'natural' ? { kind: 'natural' } : v.k === 'tuple' ? { kind: 'tuple', arity: v.f.length } : { kind: 'case', choice: v.c, count: v.n, alternative: v.j };
  const supplier = g => g.origin ?? g.paid;
  // g is an obtained value: {v, paid, origin?}; origin is there exactly for a bare none
  const operand = (g, i) => ({ position: i + 1, reference: g.v.ref, site: g.site, ...(g.origin ? { origin: g.origin } : { paid_event: g.paid }) });
  const argument = full => (g, i) => ({ position: i + 1, reference: g.v.ref, origin: g.origin, paid_event: g.origin && !full ? undefined : g.paid });
  const contribution = (g, i) => ({ access: 'argument-contribution', contribution: h(g.v), phase: 'OperandObtained', position: i + 1, reference: g.v.ref });

  const frame = f => {
    const c = { activation: f.act, child: f.child, definition: f.d, occurrence: f.o, position: f.pos, site: f.d + '.' + f.o };
    if (f.type === 'argument') return { ...c, completed: f.done.map(argument(false)), target: f.event };
    return { ...c, completed: f.done.map(operand), event: f.event, contribution_reads: f.type === 'construction' ? f.done.map(contribution) : undefined };
  };
  const pend = t => frames.filter(f => f.type === t).map(frame);

  // One priced event. E: {event,d,o,act,source,quote,w,c,class,...}
  // class 'work' | 'pair' | 'sized'; stage(ctx) returns {pub, value}
  function event(E) {
    const { d, o } = E, v = visit(d, o), at = place(d, o), before = [W, C], cb = commits, fr = [];
    const pe = { activation: E.act ?? 1, commit_ordinal: cb + 1, ...at, visit: v };
    const S = L.stopAt && L.stopAt.site === d + '\0' + o && L.stopAt.visit === big(v) ? L.stopAt : null;
    const pc = pend('construction'), pp = pend('primitive');
    const rec = { ...base, activation: E.act, balances_before: before, committed_prefix_before: cb, definition: d, event: E.event, held_account: [], initial, kind: 'private-event', occurrence: o, outstanding: [0, 0],
      pending_arguments: pend('argument'), pending_construction: pc.length ? pc : undefined, pending_primitives: pp.length ? pp : undefined, request_prefix: [], site: at.site, source: E.source, start_context: sc, trail_prefix: [], visit: v,
      fragments: fr, holds_reached: [], holds_released: [], holds_consumed: [], attempted_debit: null, debit_attempted: false, event_debit: [0, 0] };
    const prim = (route, src, pos = true) => ({ position_check: pos ? 'unreached' : undefined, result_source: src, route });
    const finish = () => {
      Object.assign(rec, { committed_pair: paid, committed_prefix_after: commits, latest_debit: latest, settled: [W, C] });
      if (linked && commits > cb && d === L.sel[0] && o === L.sel[1] && big(v) === L.sel[2]) sample = { debit: latest, available: [W, C] };
      lines.push({ ...base, ...rec });
    };
    const refuse = (axis, phase) => {
      const stop = { axis, ...at, limiting_scope: 'serial-root', phase, visit: v };
      Object.assign(rec, { phase, terminal: { stop } }); if (E.prim) rec.primitive = prim('unreached', 'unreached'); finish(); throw new End('stop', { stop, projected: { axis }, refusedCall: phase === 'WorkCheck' });
    };
    const interrupted = (extra) => ({ after: S.after, cause: S.cause, committed_pair: paid, committed_prefix: commits, ...at, outstanding_at_stop: [0, 0], phase: 'HostStop', visit: v, ...extra });
    if (S?.after === 'before-quote') {
      const stop = interrupted({});
      Object.assign(rec, { phase: 'HostStop', requested: null, deficits: null, pending_loops: [], pending_primitives: pp, terminal: { stop } }); finish(); throw new End('stop', { stop, projected: { cause: S.cause } });
    }
    const r = E.row; const w = r ? r.w : E.w; let c = r?.sized ? null : E.c;
    fr.push({ phase: 'Quote', requested: r?.certified ? [null, null] : [w, c], ...E.quote });
    if (E.class === 'pair') {
      const wo = w <= W, co = c <= C; fr.push({ phase: 'PairCheck', work_affordable: wo, construction_affordable: co });
      if (!wo || !co) { rec.requested = [w, c]; rec.deficits = [cut(w - W), cut(c - C)]; refuse(wo ? 'construction' : 'work', 'PairCheck'); }
    } else if (E.class === 'work') {
      fr.push({ phase: 'WorkCheck', affordable: w <= W }); if (w > W) { rec.requested = [w, 0n]; rec.deficits = [w - W, 0n]; refuse('work', 'WorkCheck'); }
    } else if (r.certified || w > W) {
      const D = image(r.S, C), num = z => typeof z === 'bigint' ? z : (1n << z.power) + z.plus - z.minus;
      const lo = D.kind === 'set' ? D.members[0] : D.kind === 'interval' ? D.lower : D.point, hi = D.kind === 'set' ? D.members.at(-1) : D.upper;
      const isZero = z => typeof z === 'bigint' && z === 0n;       // an expression is written only when it is above 0
      const names = { ...at, operands: E.got.map(g => g.v.ref), profile: 'a4-pair', visit: v }, d1 = sole(D);
      fr.push({ phase: 'WorkCheck', affordable: false, size_pass: 'unreached',
        width_evidence: { classification: isZero(hi) ? 'sufficient' : isZero(lo) ? 'undetermined' : 'short', deficit_image: D, exact_deficit: d1, exact_width: sole(r.S), minimum: lo, possible_widths: r.S,
          symbolic_deficit: { ...names, C, expression: `max(0,${EXPR[r.op]}-C)`, price_row: ['add', 'sub'].includes(r.op) ? r.op : r.name } },
        work_certificate: r.certified ? { available: W, power: r.b - 1n, row: 'shl.natural', width: r.b, symbolic_deficit: { ...names, W, expression: 'a+b+R+T+gamma-W', price_row: 'shl.natural' } } : undefined });
      rec.requested = r.certified ? [null, null] : [w, sole(r.S)]; rec.deficits = [r.certified ? null : w - W, d1]; refuse('work', 'WorkCheck');
    } else {
      fr.push({ phase: 'WorkCheck', affordable: true }, { phase: 'WorkHold', pair: [w, 0n], unreserved: [W - w, C] }); rec.holds_reached.push([w, 0n]);
      E.res = r.run(); c = E.res.c; const refs = E.got.map(g => g.v.ref), nm = z => z.map(t => ({ ...t, reference: refs[t.position - 1] })); E.emitRanges = nm(E.res.emit);
      if (!r.far) fr.push({ phase: 'SizePass', construction: c, digit_ranges: nm(E.res.sizeRanges), widths: E.res.div ? { quotient: bits(E.res.div[0]), remainder: bits(E.res.div[1]) } : undefined });
      if (c > C) { fr.push({ phase: 'ConstructionCheck', affordable: false, deficit: c - C }, { phase: 'Release', pair: [w, 0n] }); rec.holds_released.push([w, 0n]); rec.requested = [w, c]; rec.deficits = [0n, c - C]; refuse('construction', 'ConstructionCheck'); }
    }
    rec.requested = [w, c]; rec.deficits = [0n, 0n]; rec.holds_reached.push([w, c]);
    fr.push({ phase: 'FullHold', pair: [w, c], replaces: E.class === 'sized' ? [w, 0n] : undefined, unreserved: [W - w, C - c] });
    if (S?.after === 'hold') {
      fr.push({ phase: 'HostStop', after: 'hold', cause: S.cause, outstanding: [w, c] }, { phase: 'Release', pair: [w, c] }); rec.holds_released.push([w, c]);
      const stop = interrupted({ outstanding_at_stop: [w, c], scheduled_stage: 'after_full_hold' });
      Object.assign(rec, { phase: 'HostStop', terminal: { stop } }); if (E.prim) rec.primitive = prim(E.class === 'sized' && ['add', 'sub'].includes(E.event) ? 'natural-' + E.event : 'unreached', 'unreached');
      finish(); throw new End('stop', { stop, projected: { cause: S.cause } });
    }
    if (E.position) fr.push(E.position);
    W -= w; C -= c; commits++; paid = [paid[0] + w, paid[1] + c]; latest = [w, c];
    const { pub, value, route } = E.stage(c, cb + 1);
    fr.push({ ...pub, phase: 'Stage' }, { phase: 'Commit', debit: [w, c], paid_event: pe, publication: pub });
    Object.assign(rec, { attempted_debit: [w, c], debit_attempted: true, event_debit: [w, c], holds_consumed: [[w, c]], phase: 'Commit', terminal: { commit: pe } });
    if (E.prim) rec.primitive = prim(route, { kind: route.endsWith('wrong-kind') ? 'admitted-none' : SOURCE[E.event], reference: value.ref }, route !== 'natural-compare');
    if (S) { const stop = interrupted({ scheduled_stage: 'after_commit' }); rec.terminal.stop = stop; finish(); throw new End('stop', { stop, projected: { cause: S.cause } }); }
    finish(); return { v: value, paid: pe, visit: v };
  }

  const structure = (t, act, d, o, more) => lines.push({ ...base, kind: 'private-structure', transition: t, activation: act, available: [W, C], committed_prefix: commits, ...place(d, o), start_context: sc, ...more });

  function children(type, event, d, o, act, env, kids) {
    const f = { type, event, d, o, act, done: [] }; frames.push(f);
    for (let i = 0; i < kids.length; i++) { f.child = kids[i]; f.pos = i + 1; const g = go(d, kids[i], act, env); f.done.push({ ...g, site: place(d, kids[i]) }); }
    frames.pop(); return f.done;
  }
  const headers = (got, len) => got.map((g, i) => ({ access: 'operand-header', arity: len && g.v.k === 'tuple' ? g.v.f.length : undefined, contribution: h(g.v), kind: g.v.k, phase: 'Quote', position: i + 1, reference: g.v.ref, width: g.v.k === 'natural' ? h(g.v) : undefined }));
  const numeral = v => ({ binary_digits: v.v.toString(2), natural: v.v, reference: v.ref, width: bits(v.v) });

  function binary(op, d, o, act, env, kids) {
    const got = children('primitive', op, d, o, act, env, kids), [x, y] = got.map(g => g.v), isNew = NEW.includes(op);
    const E = { event: op, d, o, act, got, prim: true, source: { operands: got.map(operand) }, quote: { operand_headers: headers(got) } };
    if (x.k !== 'natural' || y.k !== 'natural') {
      const con = [h(x), h(y)], route = isNew ? op + '.wrong-kind' : 'wrong-kind', price = { R: 0, T: 0, alpha: con[0] + con[1], contributions: con, gamma: 1, route };
      E.quote[isNew ? 'e4_price' : op === 'compare' ? 'b8_price' : `wrong_kind_${op}_price`] = price;
      return event({ ...E, class: 'work', w: con[0] + con[1] + 1n, c: 0n, stage: () => ({ pub: { construction: 0, reference: none.ref }, value: none, route }) });
    }
    const r = row(op, x, y, W); Object.assign(E, { row: r, c: r.c, class: r.sized ? 'sized' : 'pair' });
    if (isNew) E.quote.e4_price = { K: r.K, L: r.L, R: r.R, T: r.T, a: r.a, alpha: r.alpha, b: r.b, gamma: r.gamma, p: r.p, route: r.name, divisor_classification: op === 'divmod' ? { classification: r.zero ? 'zero' : 'positive', method: r.b >= 2n ? 'validated-width' : 'zero-mark', reference: y.ref } : undefined };
    else if (op === 'compare') E.quote.b8_price = { R: 3, T: r.T, a: r.a, alpha: r.alpha, b: r.b, gamma: r.gamma, m: r.m, p: r.p, route: 'natural-compare' };
    else E.quote[`natural_${op}_price`] = { R: r.R, T: r.T, left_width: r.a, m: r.m, p: r.p, right_width: r.b, work: r.w };
    if (r.far) E.quote.header_size = { basis: 'headers', construction: 1, size_pass: 'unreached' };
    if (op === 'compare') E.stage = () => {
      const diff = x.v ^ y.v, same = r.a === r.b, top = diff === 0n ? null : bits(diff) - 1n, j = x.v < y.v ? 0n : x.v === y.v ? 1n : 2n;
      const v = name({ k: 'case', c: 'order', n: 3n, j, p: empty });
      const wit = same ? { digit_ranges: [x, y].map((z, i) => ({ ...range(i + 1, r.a - 1n, top ?? 0n, 'compare'), reference: z.ref })), first_difference: top, method: 'digits' } : { digit_ranges: [], method: 'width', widths: [r.a, r.b] };
      return { value: v, route: 'natural-compare', pub: { construction: 2, header: header(v), order_witness: wit, payload_source: { kind: 'admitted-empty-tuple', reference: empty.ref }, reference: v.ref, slots: [empty.ref] } };
    };
    else if (r.zero) E.stage = () => { const v = name({ k: 'tuple', f: [zero, x] }); return { value: v, route: r.name, pub: { construction: 3, header: header(v), reference: v.ref, slot_origins: [{ reference: ZERO, source: 'descriptor-canonical-zero' }, { reference: x.ref, source: 'obtained-dividend' }], slots: [ZERO, x.ref] } }; };
    else if (op === 'divmod') E.stage = c => {
      const [Q, R] = r.div ?? E.res.div, qv = name({ k: 'natural', v: Q }), rv = name({ k: 'natural', v: R }), v = name({ k: 'tuple', f: [qv, rv] });
      const dr = E.emitRanges ?? r.emit.map(t => ({ ...t, reference: got[t.position - 1].v.ref }));
      return { value: v, route: r.name, pub: { construction: c, digit_ranges: dr, header: header(v), natural_stages: [{ ...numeral(qv), role: 'quotient' }, { ...numeral(rv), role: 'remainder' }], reference: v.ref, slots: [qv.ref, rv.ref], widths: { quotient: bits(Q), remainder: bits(R) } } };
    };
    else E.stage = () => { const v = name({ k: 'natural', v: E.res.value }); return { value: v, route: isNew ? r.name : 'natural-' + op, pub: { ...numeral(v), digit_ranges: E.emitRanges } }; };
    return event(E);
  }

  function match(def, rule, i, args, act) {      // one head against the arguments
    const accesses = [], sub = [];
    for (let p = 0; p < args.length; p++) {
      let pat = rule.get('patterns')[p], v = args[p].v, k = 0;
      const acc = (access, more) => accesses.push({ access, parameter_position: p + 1, payload_depth: k, phase: 'RuleSelection', ...more });
      const fail = (reason, more) => ({ ok: false, accesses, sub, position: p + 1, failure: { payload_depth: k, reason, ...more } });
      for (;;) {
        if (pat[0] === 'var') {
          const g = args[p];
          sub.push({ activation: act, argument_origin: g.origin, argument_paid_event: g.paid, argument_reference: g.v.ref, binder: `${def}.r${i}.${pat[1]}`, bound_at_prefix: commits, parameter_position: p + 1, payload_depth: k, reference: v.ref, rule: i, [VAL]: v });
          break;
        }
        acc('pattern-header', { header: header(v), reference: v.ref });
        if (v.k !== 'case') return fail('non-case');
        const count = G.known.get(pat[1]);
        if (v.c !== pat[1] || v.n !== count || v.j !== pat[2]) return fail('different-tag', { expected: [pat[1], count, pat[2]], observed: [v.c, v.n, v.j] });
        acc('pattern-payload-reference', { obtained_reference: v.p.ref, reference: v.ref });
        v = v.p; k++;
        if (pat[3].length) { pat = pat[3][0]; continue; }
        acc('empty-payload-header', { header: header(v), reference: v.ref });
        if (!isEmpty(v)) return fail('non-empty-payload');
        break;
      }
    }
    return { ok: true, accesses, sub };
  }

  function call(d, o, act, env, target, kids) {
    const args = children('argument', target, d, o, act, env, kids), def = L.D.get(target); let na;
    const E = { event: 'call', d, o, act, class: 'work', w: 1n, c: 0n, source: { child_sites: kids, formals: def.pars.map(p => target + '.' + p), target }, quote: { prepayment: args.map(argument(true)) },
      stage: (c, ord) => { na = ++acts; return { pub: { activation: na, bindings: def.pars.map((p, i) => ({ binder: target + '.' + p, bound_by_commit: ord, reference: args[i].v.ref })), definition: target } }; } };
    const sel = more => structure('rule-selection', act, d, o, { ready_arguments: args.map(argument(true)), target, visit: visits.get(d + '\0' + o), ...more });
    let ev;
    try { ev = event(E); } catch (e) { if (e instanceof End && e.refusedCall && def.rules) sel({ phase: 'WorkCheck', selection: 'unreached' }); if (e instanceof End) e.refusedCall = false; throw e; }
    const mine = { paid: ev.paid }, ne = new Map();
    if (!def.rules) {
      def.pars.forEach((p, i) => ne.set(target + '.' + p, { v: args[i].v, src: { binder: target + '.' + p, bound_by_commit: ev.paid.commit_ordinal, reference: args[i].v.ref } }));
      return { v: go(target, def.root, na, ne).v, paid: ev.paid };
    }
    const rejected = [], head = { call_commit_ordinal: ev.paid.commit_ordinal, callee_activation: na, phase: 'RuleSelection' };
    for (let i = 0; i < def.rules.length; i++) {
      const m = match(target, def.rules[i], i, args, na), body = def.rules[i].get('body');
      if (!m.ok) { rejected.push({ accesses: m.accesses, discarded_bindings: m.sub, failing_position: m.position, failure: m.failure, rule: i }); continue; }
      sel({ ...head, rejected, selection: 'matched', selected: { accesses: m.accesses, body: place(target, body), rule: i, substitution: m.sub } });
      m.sub.forEach(s => ne.set(s.binder, { v: s[VAL], src: s }));
      return { v: go(target, body, na, ne).v, paid: ev.paid };
    }
    sel({ ...head, rejected, selection: 'unmatched', failure: { argument_references: args.map(g => g.v.ref), definition: target, held: [] } });
    throw new End('failure', { definition: target, args: args.map(g => g.v) });
  }

  // returns {v, paid, origin?}
  function go(d, o, act, env) {
    const n = L.D.get(d).sites.get(o);
    switch (n[0]) {
      case 'literal': { const v = L.get(n[1]); return event({ event: 'literal', d, o, act, class: 'work', w: 1n, c: 0n, source: { literal: n[1], reference: v.ref }, stage: () => ({ pub: { reference: v.ref }, value: v }) }); }
      case 'local': { const b = env.get(n[1]); return event({ event: 'local', d, o, act, class: 'work', w: 1n, c: 0n, source: b.src, stage: () => ({ pub: { reference: b.v.ref }, value: b.v }) }); }
      case 'let': {
        const g = go(d, n[1], act, env), site = d + '.' + o, pay = g.origin ? { initializer_origin: g.origin } : { initializer_paid_event: g.paid };
        const src = { binder: site, bound_at_prefix: commits, ...pay, let_site: place(d, o), reference: g.v.ref };
        structure('let-extension', act, d, o, src); return go(d, n[2], act, new Map(env).set(site, { v: g.v, src: { activation: act, ...src } }));
      }
      case 'call': return call(d, o, act, env, n[1], n[2]);
      case 'tuple': case 'case': {
        const tup = n[0] === 'tuple', kids = tup ? n[1] : [n[3]], got = children('construction', n[0], d, o, act, env, kids), j = big(kids.length);
        const count = tup ? 0n : G.known.get(n[1]);
        return event({ event: n[0], d, o, act, class: 'pair', w: got.reduce((s, g) => s + h(g.v), 0n) + j + 1n, c: j + 1n, source: tup ? { operands: got.map(operand) } : { alternative: n[2], choice: n[1], count, operands: got.map(operand) },
          quote: { arity: j, contribution_reads: got.map(contribution) },
          stage: () => { const v = name(tup ? { k: 'tuple', f: got.map(g => g.v) } : { k: 'case', c: n[1], n: count, j: n[2], p: got[0].v }); return { value: v, pub: { header: header(v), reference: v.ref, slots: got.map(g => g.v.ref) } }; } });
      }
      case 'prim': return binary(n[1], d, o, act, env, n[2]);
      case 'length': {
        const got = children('primitive', 'length', d, o, act, env, [n[1]]), t = got[0].v, E = { event: 'length', d, o, act, source: { operands: got.map(operand) }, quote: { operand_headers: headers(got, true) } };
        if (t.k !== 'tuple') return event({ ...E, class: 'work', w: h(t) + 1n, c: 0n, stage: () => ({ value: none, pub: { accesses: [], reference: none.ref, result_source: { kind: 'admitted-none', reference: none.ref }, route: 'wrong-kind' } }) });
        const j = big(t.f.length), c = bits(j);
        return event({ ...E, class: 'pair', w: 1n + c, c, stage: () => { const v = name({ k: 'natural', v: j }); return { value: v, pub: { accesses: [], arity: j, reference: v.ref, result_source: { kind: 'arity', reference: v.ref }, route: 'tuple', width: c } }; } });
      }
      case 'get': {
        const got = children('primitive', 'get', d, o, act, env, [n[1], n[2]]), [t, i] = got.map(g => g.v), E = { event: 'get', d, o, act, class: 'work', c: 0n, w: h(t) + h(i) + 1n, source: { operands: got.map(operand) }, quote: { operand_headers: headers(got) } };
        const res = (v, kind, route, accesses = []) => ({ value: v, pub: { accesses, reference: v.ref, result_source: { kind, reference: v.ref }, route } });
        if (t.k !== 'tuple' || i.k !== 'natural') return event({ ...E, stage: () => res(none, 'admitted-none', 'wrong-kind') });
        const j = big(t.f.length), inside = i.v < j;
        E.position = { phase: 'PositionCheck', accesses: j >= 1n && bits(i.v) <= bits(j) ? [{ access: 'index-value', phase: 'PositionCheck', position: 2, reference: i.ref, value: i.v }] : [], arity: j, in_range: inside, index: i.ref, tuple: t.ref };
        return event({ ...E, stage: () => { if (!inside) return res(none, 'admitted-none', 'out-of-range'); const f = t.f[Number(i.v)]; return res(f, 'field-slot', 'in-range', [{ access: 'field-slot', index: i.v, obtained_reference: f.ref, phase: 'Stage', position: 1, reference: t.ref }]); } });
      }
      case 'case_of': {
        const v = visit(d, o), choice = [n[2], G.known.get(n[2])], A = { choice, subject_prefix_before: commits, subject_site: place(d, n[1]), visit: v };
        structure('analysis-enter', act, d, o, A); const open = { act, d, o, A }; analyses.push(open);
        const g = go(d, n[1], act, env); analyses.pop(); const s = g.v, head = { access: 'subject-header', phase: 'AnalysisSelection', reference: s.ref };
        const B = { ...A, subject_header: header(s), subject_origin: supplier(g), subject_reference: s.ref };
        if (s.k !== 'case' || s.c !== choice[0] || s.n !== choice[1]) {
          structure('analysis-select', act, d, o, { ...B, accesses: [head], selection: { kind: 'Q-CaseNone', reference: none.ref } });
          return { v: none, paid: g.paid, origin: { activation: act, ...place(d, o), origin: 'Q-CaseNone', visit: v } };
        }
        const pos = n[3].findIndex(b => b[0] === s.j);
        if (pos < 0) { structure('analysis-select', act, d, o, { ...B, accesses: [head], selection: { kind: 'else', body: place(d, n[4]) } }); return go(d, n[4], act, env); }
        const binder = `${d}.${o}.b${pos}`, src = { activation: act, analysis_site: place(d, o), analysis_visit: v, binder, bound_at_prefix: commits, branch_position: pos, reference: s.p.ref, subject_origin: supplier(g), subject_reference: s.ref };
        structure('analysis-select', act, d, o, { ...B, accesses: [head, { access: 'payload-reference', obtained_reference: s.p.ref, phase: 'AnalysisSelection', reference: s.ref }], selection: { kind: 'branch', binding: src, body: place(d, n[3][pos][1]), position: pos } });
        return go(d, n[3][pos][1], act, new Map(env).set(binder, { v: s.p, src }));
      }
    }
  }

  // ---- entry, end and projection
  const shown = v => v.k === 'natural' ? v.v.toString() : v.k === 'tuple' ? '⟨' + v.f.map(shown).join(',') + '⟩' : `${v.c}.${v.j}(${shown(v.p)})`;
  const accesses = (v, arg) => {
    const out = [], b = { observer, phase: 'Projection', failure_argument: arg };
    const rd = x => { if (x.k === 'natural') { out.push({ access: 'natural-payload', ...b, reference: x.ref }); return; }
      out.push({ access: 'construction-header', ...b, reference: x.ref }); (x.f ?? [x.p]).forEach((y, i) => { out.push({ access: 'construction-slot', ...b, obtained_reference: y.ref, position: i + 1, reference: x.ref }); rd(y); }); };
    rd(v); return out;
  };
  const face = v => v.k === 'natural' ? v.v : shown(v);
  const P = { later_readable_state: {}, public_actions: [] }; let acc = [], why;
  try {
    const e = L.entry, p = L.D.get(e).pars[0], binder = e + '.' + p;
    const ev = event({ event: 'entry', d: e, o: 'entry', act: null, class: 'work', w: 1n, c: 0n, source: { binder, handle: L.offered[0], reference: input.ref }, stage: (c, ord) => ({ pub: { activation: ++acts, bindings: [{ binder, bound_by_commit: ord, reference: input.ref }], definition: e } }) });
    const g = go(e, L.D.get(e).root, 1, new Map([[binder, { v: input, src: { binder, bound_by_commit: ev.paid.commit_ordinal, reference: input.ref } }]]));
    P.result = face(g.v); acc = accesses(g.v); why = 'result';
  } catch (x) {
    if (!(x instanceof End)) throw x;
    if (x.kind === 'failure') { P.failure = { held: [], payload: { arguments: x.args.map(face), definition: x.definition } }; acc = x.args.flatMap((v, i) => accesses(v, i + 1)); why = 'failure'; }
    else { while (analyses.length) { const a = analyses.pop(); structure('analysis-subject-cut', a.act, a.d, a.o, { ...a.A, stop: x.stop }); } P.stop = x.projected; why = 'stop ' + (x.stop.axis ? x.stop.phase + ' ' + x.stop.axis : x.stop.after); }
  }
  if (linked) { P.available = sample ? sample.available : [W, C]; P.selected_debit = sample ? sample.debit : [0, 0]; }
  lines.push({ ...base, kind: 'public-projection', private_projection_accesses: acc, projection: P });
  return { code: 0, out: lines.map(l => ser(l) + '\n').join(''), why };
}
const VAL = Symbol('value');

// ---------------------------------------------------------------- command line
if (process.argv[1] && import.meta.url.endsWith(process.argv[1].split('/').pop())) {
  if (process.argv[2] === '--serve') {
    const { createInterface } = await import('node:readline');
    for await (const line of createInterface({ input: process.stdin, crlfDelay: Infinity })) {
      const t = line.indexOf('\t'); let r;
      try { r = evaluate(line.slice(t + 1), line.slice(0, t)); } catch (e) { r = { code: 9, out: String(e.stack) }; }
      const b = Buffer.from(r.out); fs.writeSync(1, `${r.code} ${b.length} ${(r.why ?? '').replace(/\n/g, ' ')}\n`); let k = 0; while (k < b.length) { try { k += fs.writeSync(1, b, k); } catch (e) { if (e.code !== 'EAGAIN') throw e; } }
    }
  } else {
    const r = evaluate(fs.readFileSync(0, 'utf8').replace(/\n$/, ''), process.argv[2]); process.stdout.write(r.out); if (r.code) console.error(r.why); process.exitCode = r.code;
  }
}
