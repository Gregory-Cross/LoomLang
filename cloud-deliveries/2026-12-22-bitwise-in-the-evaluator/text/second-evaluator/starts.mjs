// Makes my own starts and predicts them. Usage: node starts.mjs POPULATION COUNT SEED > FILE
// Each line: observer TAB exit TAB sha256 TAB why TAB start
// Populations: programs (all forms), pairs (all pairs below COUNT, each operation), long (long numbers), edges (shl certificate)
import { createHash } from 'node:crypto';
import { evaluate, ser, parse, row, bits } from './e4.mjs';
const [, , population, count, seed0] = process.argv;
let state = BigInt('0x' + createHash('sha256').update(population + ' ' + (seed0 ?? 1)).digest('hex').slice(0, 16)); // a digest, since neighbouring seeds of a counter give shifted copies of one stream
const next = () => { state = state + 0x9E3779B97F4A7C15n & (1n << 64n) - 1n; let z = state; z = (z ^ z >> 30n) * 0xBF58476D1CE4E5B9n & (1n << 64n) - 1n; z = (z ^ z >> 27n) * 0x94D049BB133111EBn & (1n << 64n) - 1n; return z ^ z >> 31n; };
const below = n => Number(next() % BigInt(n)), pick = a => a[below(a.length)], chance = p => below(1000) < p * 1000;
const long = w => { let v = 1n; for (let i = 1; i < w; i++) { if (i % 60 === 1 && w - i >= 60) { v = v << 60n | next() >> 4n; i += 59; } else v = v << 1n | next() & 1n; } return v; };
const OPS = ['add', 'sub', 'compare', 'mul', 'divmod', 'shl', 'shr', 'and', 'or', 'xor'];
const natural = v => { const s = v.toString(2); return ['natural', s.length, [...s].reverse().join('')]; };
const doc = x => ({ batch: 'R', start: x.start, context: { admission: 'A0', admission_map: 'M', build: 'B0', descriptors: { canonical: 'K0', hash: 'H0', profile: 'a4-pair' }, export: 'b', program: 'P', schedule: x.schedule ?? 'no-external-interruption', scope: 'serial-root' },
  pool: x.pool, builtin_pool: x.builtin ?? [], admissions: { h: x.input }, offered: ['h'], grant: x.grant, declarations: x.decl ?? [], program: { entry: x.entry ?? 'd', definitions: x.defs }, selection: x.selection });
function emit(d) { const text = ser(d); for (const o of ['ordinary', 'linked-exact']) { const r = evaluate(text, o); process.stdout.write([o, r.code, createHash('sha256').update(r.out).digest('hex'), r.why.replace(/[\t\n]/g, ' '), text].join('\t') + '\n'); } }
let RICH; const PLENTY = { W: 200000n, C: 1n << 60n }, LITTLE = { W: 250n, C: 1n << 60n };
// Runs once with plenty, then aims the grant at one reached event: exact, one short, half, nothing of one allowance; or a stop there.
function aim(x) {
  RICH = x.self ? LITTLE : PLENTY; x.grant = RICH; const r = evaluate(ser(doc(x)), 'ordinary'); if (r.code || r.out.includes('"pre-entry"')) { x.grant = { W: BigInt(below(200)), C: BigInt(below(20)) }; return x; }
  const ev = r.out.split('\n').filter(l => l.includes('"kind":"private-event"')).map(l => parse(l.replace(/:(true|false)([,}])/g, ':null$2'))).filter(e => e.get('terminal').has('commit'));
  const big = ev.filter(e => e.get('requested')[0] > 2n), sized = ev.filter(e => e.get('holds_reached').length === 2), e = chance(.8) && big.length ? pick(chance(.5) && sized.length ? sized : big) : pick(ev);
  const [rw, rc] = e.get('requested'), done = e.get('committed_pair'), W0 = done[0] - rw, C0 = done[1] - rc;
  const k = below(12); let W = W0 + rw, C = C0 + rc;
  if (k === 1) W--; else if (k === 2 && rc) C--; else if (k === 3 && rc) { W--; C--; } else if (k === 4) C = C0; else if (k === 5) W = W0 + BigInt(below(Number(rw < 1000n ? rw : 1000n))); else if (k === 6) { W = W0 + rw / 2n; C = C0 + rc / 2n; }
  else if (k >= 7) { W = done[0] + BigInt(below(60)); C = done[1] + BigInt(below(9)); }
  if (k === 7) { W = RICH.W; C = RICH.C; }
  x.grant = { W, C };
  if (chance(.35)) x.schedule = { selection: [e.get('definition'), e.get('occurrence'), chance(.9) ? e.get('visit') : e.get('visit') + 1n], after: pick(['before-quote', 'hold', 'commit']), cause: pick(['power', 'host "x"'.replace(/"/g, ''), 'größe']) };
  const s = chance(.5) ? e : pick(ev); x.selection = [s.get('definition'), s.get('occurrence'), chance(.95) ? s.get('visit') : 9n];
  return x;
}

function program(i) {
  const pool = {}, labels = [], put = (l, v) => { if (l in pool) return; const k = ser(v); if (labels.some(m => ser(pool[m]) === k)) return; pool[l] = v; labels.push(l); };
  for (let n = 1 + below(4); n--;) { const v = pick([0n, 1n, 2n, 3n, 5n, 7n, 8n, 12n, 31n, 255n, BigInt(below(5000)), long(30 + below(70))]); if (!labels.some(m => pool[m] === v || pool[m][3] === v)) { const e = v > 300n && chance(.5) ? natural(v) : v; if (!labels.some(m => { const p = pool[m]; return (typeof p === 'bigint' ? p : BigInt('0b' + [...p[2]].reverse().join(''))) === v; })) put('v' + (chance(.1) ? 'é' : '') + n, e); } }
  if (!labels.length) put('v', 4n);
  if (chance(.6)) put('e', ['tuple', []]);
  if ('e' in pool && chance(.7)) put('none', ['case', 'option', 2, 0, 'e']);
  const decl = [['a', 2], ['b', 1], ['Ωa', 3], ['z😀', 2], ['z', 0]].filter(() => chance(.8)); const CH = new Map([['option', 2], ['order', 3], ['truth', 2], ...decl]); const nz = [...CH.keys()].filter(c => CH.get(c));
  for (let n = below(5); n--;) { const l = 'c' + n; if (chance(.5)) put(l, ['tuple', Array.from({ length: below(3) + 1 }, () => pick(labels))]); else { const c = pick(nz); if (!(c === 'option' && 'none' in pool)) put(l, ['case', c, CH.get(c), below(CH.get(c)), pick(labels)]); } }
  let self = false; const defs = {}, names = ['d', 'f', 'g', 'constructor'], sig = { d: 1, f: 1 + below(3), g: 1 + below(2), constructor: 1 }, ruled = { d: false, f: chance(.75), g: chance(.5), constructor: chance(.3) };
  for (const dn of names) {
    const sites = {}; let k = 0; const fresh = () => { const o = pick(['n', 's', 'q', 'b']) + k++; return o; };
    const pars = Array.from({ length: sig[dn] }, (_, j) => 'pqt'[j]);
    const expr = (env, depth, plain) => {
      const o = fresh(); sites[o] = null; const sub = (e = env, p = false) => expr(e, depth - 1, p);
      let kind = depth <= 0 ? pick(['literal', 'local', 'local']) : pick(['prim', 'prim', 'prim', 'prim', 'call', 'call', 'let', 'let', 'tuple', 'case', 'case', 'case_of', 'case_of', 'length', 'get', 'literal', 'local']);
      if (plain && kind === 'case_of' && !chance(.01)) kind = 'prim';
      if (kind === 'local' && !env.length) kind = 'literal';
      const callees = names.slice(names.indexOf(dn) + 1); if (kind === 'call' && dn === 'f' && ruled.f && chance(.3)) { callees.push('f'); self = true; } if (kind === 'call' && !callees.length) kind = 'tuple';
      const n = { literal: () => ['literal', pick(labels)], local: () => ['local', pick(env)],
        prim: () => { const l = sub(env, true); return ['prim', pick(OPS), [l, chance(.12) ? l : sub(env, true)]]; },
        call: () => { const t = pick(callees); return ['call', t, Array.from({ length: sig[t] }, () => sub())]; },
        let: () => { const a = sub(); return ['let', a, sub([...env, dn + '.' + o], plain)]; }, tuple: () => ['tuple', Array.from({ length: below(4) }, () => sub())],
        case: () => { const c = pick(nz); return ['case', c, below(CH.get(c)), sub()]; }, length: () => ['length', sub(env, true)], get: () => ['get', sub(env, true), sub(env, true)],
        case_of: () => { const c = pick([...CH.keys()]), s = sub(), js = [...Array(CH.get(c)).keys()].filter(() => chance(.6)).sort(() => chance(.5) ? 1 : -1); const br = js.map((j, p) => [j, sub([...env, `${dn}.${o}.b${p}`])]); return ['case_of', s, c, br, js.length === CH.get(c) && chance(.6) ? null : sub()]; } }[kind]();
      sites[o] = n; return o;
    };
    if (!ruled[dn]) { const root = expr(pars.map(p => dn + '.' + p), dn === 'd' ? 4 : 2, false); defs[dn] = { parameters: pars, root, sites }; continue; }
    const rules = [], nr = below(4) + 1;
    for (let ri = 0; ri < nr; ri++) {
      const vars = []; const pat = dep => { if (dep <= 0 || chance(.4)) { const v = pick(['x', 'y', 'b']) + vars.length; vars.push(v); return ['var', v]; } const c = pick(nz); return ['con', c, below(CH.get(c)), chance(.35) ? [] : [pat(dep - 1)]]; };
      const patterns = pars.map(() => pat(3)); rules.push({ patterns, body: expr(vars.map(v => `${dn}.r${ri}.${v}`), 2, false) });
    }
    defs[dn] = { parameters: pars, rules, sites };
  }
  return aim({ self, start: 's' + i, pool, builtin: labels.filter(l => 'e none'.includes(l) && l.length > 0 && chance(.5)), input: pick(labels), decl, defs, selection: ['d', 'entry', 1] });
}
const one = (start, op, x, y, more = {}) => { // op on two literals, or one shared literal
  const pool = { x: natural(x) }; if (y !== x) pool.y = natural(y); pool.p = ['tuple', ['x']];
  return { start, pool, input: 'p', defs: { d: { parameters: ['p'], root: 'n0', sites: y === x && more.shared ? { n0: ['prim', op, ['n1', 'n1']], n1: ['literal', 'x'] } : { n0: ['prim', op, ['n1', 'n2']], n1: ['literal', 'x'], n2: ['literal', y === x ? 'x' : 'y'] } } }, selection: ['d', 'n0', 1] };
};
function funded(op, x, y) { let W = 1n; for (;;) { const r = row(op, { v: x }, { v: y }, W); if (!r.certified && r.w <= W) return [r.w, r.c ?? r.run().c]; W = r.certified ? 1n << r.b + 1n : r.w; } }
const N = Number(count);
if (population === 'programs') for (let i = 0; i < N; i++) emit(doc(program(i)));
if (population === 'pairs') for (const op of OPS) for (let x = 0n; x < N; x++) for (let y = 0n; y < N; y++) {
  const [w, c] = funded(op, x, y), s = `${op}-${x}-${y}`, sh = { shared: (x & 1n) === 0n };
  for (const [t, W, C] of [['F', w, c], ['W', w - 1n, c], ['C', w, c - 1n], ['Z', w - 1n, 0n], ['V', w / 2n, c / 2n]]) emit(doc({ ...one(s + t, op, x, y, sh), grant: { W: W + 3n, C } }));
}
if (population === 'long') for (let i = 0; i < N; i++) {
  const op = pick(OPS), edge = [31, 32, 33, 63, 64, 65, 95, 96, 97, 127, 128, 129, 255, 256, 257, 511, 1000, 1023, 1024, 1025, 2500];
  const width = () => chance(.6) ? pick(edge) : 1 + below(3000), form = w => pick([() => long(w), () => (1n << BigInt(w)) - 1n, () => 1n << BigInt(w - 1), () => (1n << BigInt(w - 1)) + BigInt(w > 1 ? 1 : 0)])();
  let x = form(width()), y = form(op.startsWith('sh') ? 1 + below(13) : width()); if (op === 'mul' && bits(x) * bits(y) > 1n << 40n) y = 3n; if (chance(.15) && !op.startsWith('sh')) y = x; if (chance(.05)) x = pick([0n, 1n]); if (chance(.05)) y = pick([0n, 1n]);
  const [w, c] = funded(op, x, y), [t, W, C] = pick([['F', w, c], ['F', w, c], ['W', w - 1n, c], ['C', w, c - 1n], ['Z', w - 1n, 0n], ['V', w / 3n, c / 3n]]);
  const x0 = { ...one(`${op}-L${i}${t}`, op, x, y, { shared: chance(.5) }), grant: { W: W + 3n, C } };
  if (chance(.2)) x0.schedule = { selection: ['d', 'n0', 1], after: pick(['before-quote', 'hold', 'commit']), cause: 'k' }; emit(doc(x0));
}
if (population === 'edges') for (let i = 0; i < N; i++) { // shl around the certificate, and shr around its far row
  const op = chance(.8) ? 'shl' : 'shr', b = 1 + below(chance(.3) ? 200 : 14), x = pick([0n, 1n, 2n, 3n, long(1 + below(40))]), y = pick([long(b), 1n << BigInt(b - 1), (1n << BigInt(b)) - 1n]);
  const wb = Math.max(1, b + below(6) - 4), W = pick([(1n << BigInt(wb)) - 1n, 1n << BigInt(wb - 1), long(wb)]);
  const E = 1n << BigInt(b - 1), a = bits(x), C = pick([0n, 1n, a, E + a, E + a - 1n, E + a + 1n, 2n * E + a - 1n, 2n * E + a - 2n, 2n * E + a, long(1 + below(b + 3))]);
  if (y > 20000n && op === 'shl' && x > 0n && row(op, { v: x }, { v: y }, W).w <= W) continue;
  emit(doc({ ...one(`${op}-E${i}`, op, x, y), grant: { W: W + 3n, C: C < 0n ? 0n : C } }));
}
if (population === 'computed') for (let i = 0; i < N; i++) { // operands formed in the run, zeros often, the result returned or taken apart
  const pool = { one: 1, v: pick([2, 3, 6, 9, 100]), w: natural(long(20 + below(60))) }; if (chance(.4)) pool.nil = 0; const lab = Object.keys(pool), sites = {}; let k = 0;
  const lit = l => { const o = 'n' + k++; sites[o] = ['literal', l]; return o; };
  const num = dep => { if (dep <= 0) return lit(pick(lab)); const o = 'n' + k++; sites[o] = null;
    if (chance(.3)) { const l = pick(lab); sites[o] = ['prim', pick(['sub', 'xor']), [lit(l), lit(l)]]; return o; }                       // a computed zero
    if (chance(.2)) { const t = 'n' + k++; sites[t] = ['prim', 'divmod', [num(dep - 1), num(dep - 1)]]; sites[o] = ['get', t, lit(pick('nil' in pool ? ['nil', 'one'] : ['one']))]; return o; }
    const a = num(dep - 1); sites[o] = ['prim', pick(OPS.filter(p => p !== 'compare' && p !== 'divmod')), [a, chance(.2) ? a : num(dep - 1)]]; return o; };
  const a = num(1 + below(2)), root = 'r', b = chance(.2) ? a : num(1 + below(2)); sites.r = ['prim', chance(.5) ? 'divmod' : pick(OPS), [a, b]];
  const x = aim({ start: 'k' + i, pool, input: 'one', defs: { d: { parameters: ['p'], root, sites } }, selection: ['d', 'r', 1] }); if (chance(.5)) { x.grant = { W: 200000n, C: 5000n }; delete x.schedule; } emit(doc(x));
}
