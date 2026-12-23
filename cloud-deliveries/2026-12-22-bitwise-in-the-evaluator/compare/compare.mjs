// Compares whole records, byte for byte, of e4.mjs and of the reference evaluator, for both observers.
// Usage: node compare.mjs E4.mjs EVALUATOR MODE STARTS [--jobs 4] [--part K/N] [--out DIFFERENCES.tsv] [--translate FILE]
//   MODE  translate  e4's record is first brought to the names of the base evaluator (translate.mjs)
//         raw        the evaluator already has the names of the edition
//         e3         only to test the harness: starts without the new operations go to the base evaluator under a3b-pair, and
//                    its single digits are gathered to ranges (the other known differences of E3 and E4 are removed)
//   STARTS  one start document in a line; - reads stdin
// Exit 0: no difference. Exit 1: differences. The kinds of outcome are counted, since two sides may fail alike.
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
import { spawn, fork, execFileSync } from 'node:child_process'; import { createHash } from 'node:crypto'; import { pathToFileURL, fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), [e4, binary, mode, file, ...rest] = process.argv.slice(2);
const opt = (n, d) => { const i = rest.indexOf('--' + n); return i < 0 ? d : rest[i + 1]; };
if (!['translate', 'raw', 'e3'].includes(mode)) { console.error('mode: translate, raw or e3'); process.exit(2); }
const add = (m, k, n = 1) => { m[k] = (m[k] ?? 0) + n; };

if (process.send) {                                            // one worker
  const { evaluate } = await (await import('./judge.mjs')).judge(e4), { translate, parse, ser } = await import(pathToFileURL(path.resolve(opt('translate', here + '/translate.mjs'))));
  const [k, n] = opt('part', '0/1').split('/').map(Number), lines = fs.readFileSync(file, 'utf8').split('\n').filter((l, i) => l && i % n === k);
  const run = spawn(opt('runner'), [binary], { stdio: ['pipe', 'pipe', 'inherit'] });
  const kinds = {}, events = {}, rows = {}, places = {}, first = {}, waiting = []; let runs = 0, different = 0, buf = Buffer.alloc(0), wake;
  const differences = [];
  // Gathers the digits that E3 lists one by one: the first and the last index of each operand.
  const gather = v => {
    if (Array.isArray(v)) return v.map(gather); if (typeof v === 'string') return v;
    const m = new Map(), stage = v.has('"binary_digits"') && !v.has('"role"');
    for (const [key, x] of v) {
      if (key === '"digit_reads"') {
        const by = new Map(); for (const r of x) { const p = r.get('"position"'); if (!by.has(p)) by.set(p, []); by.get(p).push(r); }
        m.set('"digit_ranges"', [...by].sort().map(([p, rs]) => new Map([['"first"', rs[0].get('"index"')], ['"last"', rs.at(-1).get('"index"')], ['"position"', p], ['"reference"', rs[0].get('"reference"')], ['"sweep"', rs[0].get('"sweep"') ?? '"column"']])));
      } else if (!(stage && key === '"accesses"')) m.set(key, gather(x));
    }
    return m;
  };
  // In E3 the Stage of add and sub has no digits: take them from the size pass, which reads the same.
  const e3 = out => out.replaceAll('"a3b-pair"', '"a4-pair"').split('\n').map(l => { if (!l) return l; const v = gather(parse(l)); const fr = v.get('"fragments"');
    if (fr) { const size = fr.find(f => f.get('"phase"') === '"SizePass"'); for (const f of fr) for (const t of [f, f.get('"publication"')]) if (t?.has('"binary_digits"') && !t.has('"digit_ranges"')) t.set('"digit_ranges"', size.get('"digit_ranges"')); } return ser(v); }).join('\n');
  const where = (a, b, at = '') => {
    if (typeof a === 'string' || typeof b === 'string' || Array.isArray(a) !== Array.isArray(b)) return ser(a) === ser(b) ? null : at || '/';
    if (Array.isArray(a)) { for (let i = 0; i < Math.max(a.length, b.length); i++) { if (i >= a.length || i >= b.length) return at + '/length'; const w = where(a[i], b[i], at + '/' + (a[i] instanceof Map && a[i].get('"phase"') ? a[i].get('"phase"').slice(1, -1) : i)); if (w) return w; } return null; }
    for (const key of new Set([...a.keys(), ...b.keys()])) { const p = at + '/' + key.slice(1, -1); if (!a.has(key)) return p + ' (evaluator only)'; if (!b.has(key)) return p + ' (e4 only)'; const w = where(a.get(key), b.get(key), p); if (w) return w; }
    return null;
  };
  const settle = (job, code, out, err) => {
    runs++; add(kinds, job.kind);
    for (const l of job.want.split('\n')) { const e = /"event":"([a-z]+)","event_debit"/.exec(l); if (e) add(events, e[1] + ' ' + /"phase":"([A-Za-z]+)",(?:"primitive"|"request_prefix")/.exec(l)[1]); for (const r of l.matchAll(/"route":"([a-z]+\.[a-z-]+)"/g)) add(rows, r[1]); }
    if (mode === 'e3' && !code) out = e3(out);
    if (code === job.code && (code || out === job.want)) return;
    different++; let p;
    if (code !== job.code) p = `exit ${job.code} of e4, ${code} of the evaluator: ${(code ? err : job.why).trim().slice(0, 100)}`;
    else { const a = job.want.split('\n'), b = out.split('\n'); let i = 0; while (a[i] === b[i]) i++;
      try { p = a[i] && b[i] ? where(parse(a[i]), parse(b[i])) ?? 'spelling only' : 'number of lines'; } catch (e) { p = 'unreadable: ' + e.message; }
      p = (/"event":"([a-z]+)","event_debit"/.exec(a[i] ?? '')?.[1] ?? /"transition":"([a-z-]+)"/.exec(a[i] ?? '')?.[1] ?? 'projection') + ' ' + p; }
    add(places, p); first[p] ??= job.text; if (differences.length < 200) differences.push([p, job.observer, job.text, job.want, out].join('\t').replaceAll('\n', '␊'));
  };
  run.stdout.on('data', d => { buf = buf.length ? Buffer.concat([buf, d]) : d;
    for (;;) { const nl = buf.indexOf(10); if (nl < 0) return; const [c, o, e] = buf.subarray(0, nl).toString().split(' ').map(Number); if (buf.length < nl + 1 + o + e) return;
      const out = buf.subarray(nl + 1, nl + 1 + o).toString(), err = buf.subarray(nl + 1 + o, nl + 1 + o + e).toString(); buf = buf.subarray(nl + 1 + o + e); settle(waiting.shift(), c, out, err); wake?.(); } });
  for (const text of lines) for (const observer of ['ordinary', 'linked-exact']) {
    while (waiting.length > 24) await new Promise(r => { wake = r; });
    const r = evaluate(text, observer); let want = r.out;
    if (mode !== 'raw') want = translate(want, text);
    waiting.push({ text, observer, want, code: r.code, why: r.why, kind: r.code ? 'exit 2' : (want.includes('"kind":"pre-entry"') ? 'before entry ' : '') + r.why + (want.includes('"work_certificate"') ? ', certified' : '') });
    const d = parse(text), key = d.get('"batch"').slice(1, -1) + '/' + d.get('"start"').slice(1, -1), b = Buffer.from(mode === 'e3' ? text.replaceAll('"a4-pair"', '"a3b-pair"') : text);
    run.stdin.write(`${key}\t${observer}\t${b.length}\n`); run.stdin.write(b);
    await new Promise(setImmediate);
  }
  while (waiting.length) await new Promise(r => { wake = r; });
  run.stdin.end(); process.send({ kinds, events, rows, places, first, runs, different, differences }, () => process.exit(0));
} else {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'loom-compare-')), runner = tmp + '/runmany', jobs = Number(opt('jobs', 4)), [K, N] = opt('part', '0/1').split('/').map(Number), t0 = Date.now();
  execFileSync('cc', ['-O2', '-o', runner, here + '/runmany.c']);
  const lines = fs.readFileSync(file === '-' ? 0 : file, 'utf8').split('\n').filter((l, i) => l && i % N === K), mine = tmp + '/starts'; fs.writeFileSync(mine, lines.join('\n') + '\n');
  const sum = { kinds: {}, events: {}, rows: {}, places: {}, first: {}, runs: 0, different: 0, differences: [] };
  await Promise.all(Array.from({ length: jobs }, (_, j) => new Promise((done, fail) => { let ok = false;
    const w = fork(fileURLToPath(import.meta.url), [e4, binary, mode, mine, '--part', j + '/' + jobs, '--runner', runner, ...(opt('translate') ? ['--translate', opt('translate')] : [])]);
    w.on('message', m => { ok = true; for (const t of ['kinds', 'events', 'rows', 'places']) for (const [k, v] of Object.entries(m[t])) add(sum[t], k, v); sum.first = { ...m.first, ...sum.first }; sum.runs += m.runs; sum.different += m.different; sum.differences.push(...m.differences); });
    w.on('exit', c => ok ? done() : fail(new Error('a worker ended without an answer, exit ' + c))); })));
  fs.rmSync(tmp, { recursive: true });
  const show = (t, o) => { console.log(t); for (const [k, v] of Object.entries(o).sort((a, b) => b[1] - a[1])) console.log(String(v).padStart(9) + '  ' + k); };
  show('Endings', sum.kinds); show('Events by the phase that ended them', sum.events); show('Rows named in the records (one event names its row more than once)', sum.rows);
  if (sum.different) { show('First differing place', sum.places); for (const [k, t] of Object.entries(sum.first).slice(0, 12)) console.log('  ' + k + '\n    ' + t.slice(0, 1500)); }
  if (opt('out')) fs.writeFileSync(opt('out'), sum.differences.map(l => l + '\n').join(''));
  const distinct = new Set(lines.map(l => createHash('sha256').update(l.replace(/"start":"[^"]*"/, '')).digest('hex'))).size;
  console.log(`starts ${lines.length}, different starts ${distinct} (labels aside), runs ${sum.runs}, DIFFERENCES ${sum.different}, ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  if (sum.runs !== 2 * lines.length) { console.error('not every start was run'); process.exit(3); }
  process.exit(sum.different ? 1 : 0);
}
