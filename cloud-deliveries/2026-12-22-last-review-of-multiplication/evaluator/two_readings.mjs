// The smallest starts at which two readings of a sentence give different bytes. Writes two-readings/*.json and prints what the text's program and mine write.
import fs from 'node:fs'; import { evaluate, ser } from './e4.mjs';
const mk = (name, defs, more = {}) => { const t = ser({ batch: 'T', start: name, context: { admission: 'A', admission_map: 'M', build: 'B', descriptors: { canonical: 'K', hash: 'H', profile: 'a4-pair' }, export: 'b', program: 'P', schedule: more.schedule ?? 'no-external-interruption', scope: 'serial-root' },
  pool: { e: ['tuple', []], none: ['case', 'option', 2, 0, 'e'], v5: 5, v7: 7, box: ['case', 'a', 2, 1, 'v7'] }, builtin_pool: ['e', 'none'], admissions: { h: more.input ?? 'v5' }, offered: ['h'], grant: { W: 5000, C: 50 }, declarations: [['a', 2]], program: { entry: 'd', definitions: defs }, selection: ['d', 'entry', 1] });
  fs.writeFileSync(`two-readings/${name}.json`, t + '\n'); const r = evaluate(t, 'ordinary'); return r.out.trimEnd().split('\n').map(x => JSON.parse(x)); };
const d = (root, sites) => ({ parameters: ['p'], root, sites }), show = (n, x) => console.log(n + ': ' + JSON.stringify(x));
let r = mk('empty-payload', { d: d('c', { c: ['call', 'f', ['x']], x: ['local', 'd.p'] }), f: { parameters: ['q'], rules: [{ patterns: [['con', 'a', 1, []]], body: 'z' }], sites: { z: ['literal', 'v5'] } } }, { input: 'box' });
show('1. depth in `failure` of a payload that is not empty', r.find(e => e.rejected).rejected[0].failure);
r = mk('bare-body', { d: d('l', { l: ['let', 'o', 'z'], o: ['case_of', 's', 'a', [[1, 'i']], 'y'], s: ['local', 'd.p'], i: ['case_of', 't', 'a', [], 'u'], t: ['literal', 'v5'], u: ['literal', 'v5'], y: ['literal', 'v5'], z: ['local', 'd.l'] }) }, { input: 'box' });
show('2. origin of a none that the chosen body returned', r.find(e => e.transition === 'let-extension').initializer_origin);
r = mk('bare-subject', { d: d('c', { c: ['call', 'f', ['o']], o: ['case_of', 'i', 'a', [], 'y'], i: ['case_of', 't', 'a', [], 'u'], t: ['literal', 'v5'], u: ['literal', 'v5'], y: ['literal', 'v5'] }), f: d('z', { z: ['literal', 'v5'] }) });
show('3. payment of a bare none whose subject was bare', { origin: r.find(e => e.event === 'call').fragments[0].prepayment[0].origin.site, paid: r.find(e => e.event === 'call').fragments[0].prepayment[0].paid_event.site });
r = mk('ruled-call-stopped', { d: d('c', { c: ['call', 'f', ['x']], x: ['local', 'd.p'] }), f: { parameters: ['q'], rules: [{ patterns: [['var', 'x']], body: 'z' }], sites: { z: ['literal', 'v5'] } } }, { schedule: { selection: ['d', 'c', 1], after: 'commit', cause: 'k' } });
show('4. lines after a paid ruled call that is stopped at `commit`', r.slice(3).map(e => e.transition ?? e.kind));
r = mk('failure-in-a-subject', { d: d('o', { o: ['case_of', 'c', 'a', [], 'y'], y: ['literal', 'v5'], c: ['call', 'f', ['x']], x: ['local', 'd.p'] }), f: { parameters: ['q'], rules: [{ patterns: [['con', 'a', 0, []]], body: 'z' }], sites: { z: ['literal', 'v5'] } } });
show('5. lines after a call without a matching rule, inside an open analysis', r.slice(-2).map(e => e.transition ?? e.kind));
r = mk('shared-twice', { d: d('m', { m: ['let', 'c1', 'c2'], c1: ['call', 'f', ['x']], x: ['local', 'd.p'], c2: ['call', 'f', ['y']], y: ['local', 'd.p'] }), f: d('w', { w: ['prim', 'mul', ['k', 'k']], k: ['local', 'f.p'] }) });
show('6. visits of a shared operand', r.filter(e => e.site === 'f.k').map(e => e.visit));
