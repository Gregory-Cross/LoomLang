// Starts for the comparison, one document in a line. Usage:
//   node starts.mjs E4.mjs author CASES > FILE            the author's starts without mul and divmod (CASES: the folder with checks.json)
//   node starts.mjs E4.mjs POPULATION COUNT SEED [OPS]    POPULATION: pairs, programs, long, edges, formed
// OPS is a list with commas; without it: add, sub, compare, shl, shr, and, or, xor. The forms and the aiming of grants follow
// evaluator/starts.mjs of the last review; the draws, the seeds and `formed` are new. Starts that repeat are left out.
import fs from 'node:fs'; import { createHash } from 'node:crypto';
import { parse as read } from './translate.mjs';
import { judge } from './judge.mjs';
const [, , e4, population, count, seed = '1', ops] = process.argv, { evaluate, ser, row, bits } = await judge(e4);
const OPS = ops ? ops.split(',') : ['add', 'sub', 'compare', 'shl', 'shr', 'and', 'or', 'xor'], BIT = OPS.filter(o => ['shl', 'shr', 'and', 'or', 'xor'].includes(o));
if (OPS.some(o => o === 'divmod')) throw new Error('the translation has no division');
const numeric = OPS.filter(o => o !== 'compare');
let state = createHash('sha256').update(`bitwise ${population} ${seed}`).digest(), at = 0;          // SHA-256 in a chain: neighbouring seeds share nothing
const next = () => { if (at > 24) { state = createHash('sha256').update(state).digest(); at = 0; } const v = state.readBigUInt64LE(at); at += 8; return v; };
const below = n => Number(next() % BigInt(n)), pick = a => a[below(a.length)], chance = p => below(1000) < p * 1000;
const long = w => { let v = 1n; for (let k = w - 1; k > 0; k -= 60) { const t = BigInt(Math.min(k, 60)); v = v << t | next() & (1n << t) - 1n; } return v; };
const natural = v => { const s = v.toString(2); return ['natural', s.length, [...s].reverse().join('')]; };
const doc = x => ({ batch: 'E4', start: x.start, context: { admission: 'A0', admission_map: 'M', build: 'B0', descriptors: { canonical: 'K0', hash: 'H0', profile: 'a4-pair' }, export: 'b', program: 'P', schedule: x.schedule ?? 'no-external-interruption', scope: 'serial-root' },
  pool: x.pool, builtin_pool: x.builtin ?? [], admissions: { h: x.input }, offered: ['h'], grant: x.grant, declarations: x.decl ?? [], program: { entry: 'd', definitions: x.defs }, selection: x.selection });
const seen = new Set(); let repeated = 0;
const emit = d => { const start = d.start; d.start = ''; const k = createHash('sha256').update(ser(d)).digest('hex'); d.start = start; if (seen.has(k)) { repeated++; return; } seen.add(k); process.stdout.write(ser(d) + '\n'); };

// Runs once with plenty, then sets grant, stop and selection by what that run reached.
const num = p => p.map(BigInt), g = (m, k) => m.get('"' + k + '"'), word = t => t.slice(1, -1);
function aim(x) {
  x.selection = ['d', 'entry', 1n]; const rich = x.self ? { W: 250n, C: 1n << 60n } : { W: 200000n, C: 1n << 60n }; x.grant = rich;
  const r = evaluate(ser(doc(x)), 'ordinary'); if (r.code || r.out.includes('"pre-entry"')) { x.grant = { W: BigInt(below(200)), C: BigInt(below(20)) }; return x; }
  const ev = r.out.split('\n').filter(l => l.includes('"kind":"private-event"') && l.includes('"terminal":{"commit"')).map(l => read(l)).map(e => ({ d: word(g(e, 'definition')), o: word(g(e, 'occurrence')), v: BigInt(g(e, 'visit')), op: word(g(e, 'event')), q: num(g(e, 'requested')), done: num(g(e, 'committed_pair')) }));
  const priced = ev.filter(e => e.q[0] > 2n), bitwise = priced.filter(e => BIT.includes(e.op)), e = bitwise.length && chance(.6) ? pick(bitwise) : priced.length && chance(.8) ? pick(priced) : pick(ev);
  const [w, c] = e.q, W0 = e.done[0] - w, C0 = e.done[1] - c;                      // what is left when e is reached with exactly W0+w, C0+c: w and c
  const cut = z => z > 0n ? z : 0n;
  [x.grant.W, x.grant.C] = pick([() => [W0 + w, C0 + c], () => [W0 + w - 1n, C0 + c], () => [W0 + w, cut(C0 + c - 1n)], () => [W0 + w - 1n, cut(C0 + c - 1n)], () => [W0 + w, C0], () => [W0 + w - 1n, C0],
    () => [W0 + BigInt(below(w < 1000n ? w : 1000n)), C0 + BigInt(below(Number(c < 50n ? c : 50n) + 1))], () => [W0 + w / 2n, C0 + c / 2n],
    ...Array(5).fill(() => [e.done[0] + BigInt(below(80)), e.done[1] + BigInt(below(12))]), () => [rich.W, rich.C]])();
  if (chance(.35)) x.schedule = { selection: [e.d, e.o, chance(.9) ? e.v : e.v + 1n], after: pick(['before-quote', 'hold', 'commit']), cause: pick(['power', 'host', 'größe']) };
  const s = chance(.5) ? e : pick(ev); x.selection = [s.d, s.o, chance(.95) ? s.v : 9n]; return x;
}

const value = p => typeof p === 'bigint' || typeof p === 'number' ? BigInt(p) : p[0] === 'natural' ? BigInt('0b' + [...p[2]].reverse().join('')) : null;
function program(i) {
  const pool = {}, labels = [], put = (l, v) => { const n = value(v), k = ser(v); if (l in pool || labels.some(m => ser(pool[m]) === k || n !== null && value(pool[m]) === n)) return; pool[l] = v; labels.push(l); };
  for (let n = 2 + below(4); n--;) { const v = pick([0n, 1n, 2n, 3n, 4n, 6n, 7n, 8n, 13n, 31n, 32n, 255n, BigInt(below(4000)), long(20 + below(80))]); put('v' + n + (chance(.05) ? 'é' : ''), v > 300n && chance(.5) ? natural(v) : v); }
  if (chance(.6)) put('e', ['tuple', []]); if ('e' in pool && chance(.7)) put('none', ['case', 'option', 2, 0, 'e']);
  const decl = [['a', 2], ['b', 1], ['Ωa', 3], ['z', 0]].filter(() => chance(.8)), CH = new Map([['option', 2], ['order', 3], ['truth', 2], ...decl]), nz = [...CH.keys()].filter(c => CH.get(c));
  for (let n = below(4); n--;) { const l = 'c' + n; if (chance(.5)) put(l, ['tuple', Array.from({ length: below(3) + 1 }, () => pick(labels))]); else { const c = pick(nz), j = below(CH.get(c)), p = pick(labels); if (!(c === 'option' && j === 0 && p === 'e')) put(l, ['case', c, CH.get(c), j, p]); } }
  let self = false; const defs = {}, names = ['d', 'f', 'g', 'h'], sig = { d: 1, f: 1 + below(3), g: 1 + below(2), h: 1 }, ruled = { d: false, f: chance(.7), g: chance(.5), h: chance(.3) };
  for (const dn of names) {
    const sites = {}, pars = 'pqt'.slice(0, sig[dn]).split(''), callable = names.slice(names.indexOf(dn) + 1); let k = 0;
    const expr = (env, depth, plain) => {
      const o = pick(['n', 's', 'q']) + k++; sites[o] = null; const sub = (e = env, p = false) => expr(e, depth - 1, p);
      let kind = depth <= 0 ? pick(['literal', 'local', 'local']) : pick(['prim', 'prim', 'prim', 'prim', 'prim', 'prim', 'call', 'call', 'let', 'let', 'tuple', 'case', 'case', 'case_of', 'case_of', 'length', 'get', 'literal', 'local']);
      if (plain && kind === 'case_of' && !chance(.01)) kind = 'prim'; if (kind === 'local' && !env.length) kind = 'literal';
      const to = dn === 'f' && ruled.f && chance(.3) ? ['f'] : callable; if (kind === 'call' && !to.length) kind = 'tuple';
      sites[o] = { literal: () => ['literal', pick(labels)], local: () => ['local', pick(env)],
        prim: () => { const l = sub(env, true); return ['prim', BIT.length && chance(.65) ? pick(BIT) : pick(OPS), [l, chance(.12) ? l : sub(env, true)]]; },
        call: () => { const t = pick(to); if (t === dn) self = true; return ['call', t, Array.from({ length: sig[t] }, () => sub())]; },
        let: () => { const a = sub(); return ['let', a, sub([...env, dn + '.' + o], plain)]; }, tuple: () => ['tuple', Array.from({ length: below(4) }, () => sub())],
        case: () => { const c = pick(nz); return ['case', c, below(CH.get(c)), sub()]; }, length: () => ['length', sub(env, true)], get: () => ['get', sub(env, true), sub(env, true)],
        case_of: () => { const c = pick([...CH.keys()]), s = sub(), js = [...Array(CH.get(c)).keys()].filter(() => chance(.6)); if (chance(.5)) js.reverse(); const br = js.map((j, p) => [j, sub([...env, `${dn}.${o}.b${p}`])]); return ['case_of', s, c, br, js.length === CH.get(c) && chance(.6) ? null : sub()]; } }[kind]();
      return o;
    };
    if (!ruled[dn]) { const root = expr(pars.map(p => dn + '.' + p), dn === 'd' ? 4 : 2, false); defs[dn] = { parameters: pars, root, sites }; continue; }
    const rules = [];
    for (let ri = 0, nr = 1 + below(4); ri < nr; ri++) {
      const vars = [], pat = dep => { if (dep <= 0 || chance(.4)) { const v = pick(['x', 'y']) + vars.length; vars.push(v); return ['var', v]; } const c = pick(nz); return ['con', c, below(CH.get(c)), chance(.35) ? [] : [pat(dep - 1)]]; };
      const patterns = pars.map(() => pat(3)); rules.push({ patterns, body: expr(vars.map(v => `${dn}.r${ri}.${v}`), 2, false) });
    }
    defs[dn] = { parameters: pars, rules, sites };
  }
  return aim({ self, start: 'p' + seed + '-' + i, pool, builtin: labels.filter(l => ['e', 'none'].includes(l) && chance(.5)), input: pick(labels), decl, defs });
}
// one operation on two literals; `shared`: one site in both places
const one = (start, op, x, y, shared) => ({ start, pool: { x: natural(x), ...(y === x ? {} : { y: natural(y) }), p: ['tuple', ['x']] }, input: 'p', selection: ['d', 'n0', 1],
  defs: { d: { parameters: ['p'], root: 'n0', sites: y === x && shared ? { n0: ['prim', op, ['n1', 'n1']], n1: ['literal', 'x'] } : { n0: ['prim', op, ['n1', 'n2']], n1: ['literal', 'x'], n2: ['literal', y === x ? 'x' : 'y'] } } } });
const price = (op, x, y) => { let W = 1n; for (;;) { const r = row(op, { v: x }, { v: y }, W); if (!r.certified && r.w <= W) return [r.w, r.c ?? r.run().c]; W = r.certified ? 1n << r.b + 1n : r.w; } };
const less = z => z > 0n ? z - 1n : 0n, FIVE = (w, c) => [['F', w, c], ['W', w - 1n, c], ['C', w, less(c)], ['Z', w - 1n, 0n], ['H', w / 2n, c / 2n]];
const N = Number(count);

if (population === 'author') {
  const checks = JSON.parse(fs.readFileSync(count + '/checks.json', 'utf8')).starts; let kept = 0;
  for (const [n, c] of Object.entries(checks)) { const t = fs.readFileSync(count + '/' + c.file, 'utf8').trimEnd(); if (createHash('sha256').update(fs.readFileSync(count + '/' + c.file)).digest('hex') !== c.sha256) throw new Error('digest of ' + n);
    if (/\["prim",\s*"(mul|divmod)"/.test(t)) continue; if (t.includes('\n')) throw new Error(n); process.stdout.write(t + '\n'); kept++; }
  console.error(`${kept} of ${Object.keys(checks).length} starts have neither mul nor divmod`); process.exit(0);
}
if (population === 'pairs') for (const op of OPS) for (let x = 0n; x < N; x++) for (let y = 0n; y < N; y++) { const [w, c] = price(op, x, y); for (const [t, W, C] of FIVE(w, c)) emit(doc({ ...one(`${op}-${x}-${y}${t}`, op, x, y, (x & 1n) === 0n), grant: { W: W + 3n, C } })); }
if (population === 'programs') for (let i = 0; i < N; i++) emit(doc(program(i)));
if (population === 'long') for (let i = 0; i < N; i++) {
  const edge = [31, 32, 33, 61, 62, 63, 64, 65, 66, 95, 96, 97, 127, 128, 129, 191, 192, 255, 256, 257, 511, 512, 1023, 1024, 1025, 2047, 2500], op = pick(BIT.length && chance(.75) ? BIT : OPS), shift = op.startsWith('sh');
  const width = () => chance(.65) ? pick(edge) : 1 + below(2500), form = w => pick([() => long(w), () => (1n << BigInt(w)) - 1n, () => 1n << BigInt(w - 1), () => (1n << BigInt(w - 1)) + (w > 1 ? 1n : 0n)])();
  let x = form(width()), y = shift ? pick([() => form(1 + below(12)), () => BigInt(pick(edge)), () => { const a = bits(x); return a + BigInt(below(5)) - 2n; }])() : chance(.3) ? form(Number(bits(x))) : form(width());
  if (y < 0n) y = 0n; if (!shift && chance(.1)) y = x; if (!shift && chance(.15)) y = x ^ long(1 + below(Number(bits(x)))); if (chance(.05)) x = pick([0n, 1n]); if (chance(.05)) y = pick([0n, 1n]);
  const [w, c] = price(op, x, y), [t, W, C] = pick([['F', w, c], ...FIVE(w, c)]), s = { ...one(`${op}-L${seed}-${i}${t}`, op, x, y, chance(.5)), grant: { W: W + 3n, C } };
  if (chance(.2)) s.schedule = { selection: ['d', 'n0', 1], after: pick(['before-quote', 'hold', 'commit']), cause: 'k' }; emit(doc(s));
}
if (population === 'edges') for (let i = 0; i < N; i++) {                          // the certificate of shl, the far row of shr, the ends of S and D
  const op = chance(.8) ? 'shl' : 'shr', b = 1 + below(chance(.3) ? 200 : 14), x = pick([0n, 1n, 2n, 3n, long(1 + below(40))]), y = pick([long(b), 1n << BigInt(b - 1), (1n << BigInt(b)) - 1n, 0n]), wb = Math.max(1, Number(bits(y)) + below(6) - 4);
  const W = pick([(1n << BigInt(wb)) - 1n, 1n << BigInt(wb - 1), long(wb)]), E = 1n << bits(y) - 1n, a = bits(x), C = pick([0n, 1n, a, less(a), E, E + 1n, E + a, E + a - 1n, E + a + 1n, 2n * E + a - 1n, 2n * E + a - 2n, 2n * E + a, long(1 + below(b + 3))]);
  if (op === 'shl' && y > 20000n && x > 0n) { const r = row(op, { v: x }, { v: y }, W); if (!r.certified && r.w <= W) continue; }
  const s = { ...one(`${op}-E${seed}-${i}`, op, x, y), grant: { W: W + 3n, C } }; if (chance(.1)) s.schedule = { selection: ['d', 'n0', 1], after: pick(['before-quote', 'hold', 'commit']), cause: 'k' }; emit(doc(s));
}
if (population === 'formed') for (let i = 0; i < N; i++) {                         // operands formed in the run: zeros, equal contents, equal to the pool, tuples of them
  const pool = { one: 1, v: pick([2, 3, 6, 9, 100]), w: natural(long(20 + below(60))) }; if (chance(.4)) pool.nil = 0; if (chance(.3)) pool.e = ['tuple', []]; if ('e' in pool && chance(.5)) pool.no = ['case', 'option', 2, 0, 'e']; if (chance(.3)) pool.t = ['tuple', ['one', 'v']];
  const lab = ['one', 'v', 'w', ...('nil' in pool ? ['nil'] : [])], sites = {}; let k = 0; const site = n => { const o = 'n' + k++; sites[o] = n; return o; }, lit = l => site(['literal', l]), zeroing = numeric.filter(o => o === 'sub' || o === 'xor');
  const number = dep => { if (dep <= 0) return lit(pick(lab)); const o = site(null);
    if (zeroing.length && chance(.3)) { const l = pick(lab); sites[o] = ['prim', pick(zeroing), [lit(l), lit(l)]]; return o; }
    if (chance(.1)) { sites[o] = ['length', site(['tuple', Array.from({ length: below(4) }, () => lit(pick(lab)))])]; return o; }
    if (numeric.includes('or') && chance(.15)) { const l = pick(lab); sites[o] = ['prim', pick(['or', 'and']), [lit(l), lit(l)]]; return o; }     // the pool's own content again
    const op = pick(numeric), a = number(dep - 1); sites[o] = ['prim', op, [a, chance(.2) ? a : op.startsWith('sh') ? lit(pick(['one', 'v'])) : number(dep - 1)]]; return o; };
  const thing = dep => { const n = below(9); if (n < 4 || dep <= 0) return number(2); if (n < 6) return site(['tuple', Array.from({ length: below(3) + (chance(.8) ? 1 : 0) }, () => thing(dep - 1))]);
    if (n < 7) return site(['case', 'option', below(2), thing(dep - 1)]); if (n < 8) return site(['case', 'option', 0, site(['tuple', []])]); return OPS.includes('compare') ? site(['prim', 'compare', [number(1), number(1)]]) : number(1); };
  const root = 'r', shape = below(4); sites.r = null; const a = number(1 + below(2));
  sites.r = shape < 2 ? ['prim', pick(OPS), [a, chance(.2) ? a : number(1 + below(2))]] : ['tuple', [a, thing(2), thing(2)]];
  const x = aim({ start: `k${seed}-${i}`, pool, builtin: Object.keys(pool).filter(l => ['e', 'no'].includes(l) && chance(.5)), input: 't' in pool ? 't' : 'one', defs: { d: { parameters: ['p'], root, sites } } }); if (chance(.5)) { x.grant = { W: 200000n, C: 5000n }; delete x.schedule; } emit(doc(x));
}
console.error(`${population} ${seed}: ${seen.size} different starts, ${repeated} repeated ones left out`);
