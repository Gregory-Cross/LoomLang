// Plants one fault at a time in a copy of e4.mjs and asks whether the starts notice it.
// Usage: node plant.mjs SCRATCH PART PARTS FILES   (FILES: predictions that the author's program confirmed)
import fs from 'node:fs'; import { createHash } from 'node:crypto'; import { pathToFileURL } from 'node:url';
const [, , dir, part, parts, ...files] = process.argv, src = fs.readFileSync(new URL('./e4.mjs', import.meta.url), 'utf8');
const F = [
  ['none (control)', '', ''],
  ['mul: gamma without R', '2n * (a * b + a + b)', '2n * (a * b)'],
  ['mul: S for width 1', 'min(a, b) === 1n ? set(1n, m)', 'false ? set(1n, m)'],
  ['division: one round less', '2n * K * (3n * B + 1n)', '2n * (K - 1n) * (3n * B + 1n)'],
  ['division: always a subtract range', 'if (Q > 0n) rs.push', 'rs.push'],
  ['division: compare range upward', "range(2, b - 1n, 0n, 'compare')", "range(2, 0n, b - 1n, 'compare')"],
  ['division by zero shown without p', "{ name: 'divmod.zero', c: 3n, zero: true }", "{ name: 'divmod.zero', c: 3n, zero: true, p: undefined }"],
  ['short row: K not raised to 1', 'const K = max(1n, a - b + 1n)', 'const K = a - b + 1n'],
  ['shl: certificate one later', 'if (b >= bits(W) + 2n)', 'if (b >= bits(W) + 3n)'],
  ['shl: certified lower end not cut at 0', '(1n << s.power) + s.plus > s.minus + C;', 'true;'],
  ['shl: zero test for all widths', "if (a === 1n) sr.push", 'sr.push'],
  ['shl: point and interval not joined', 'point === 0n && lower === 0n', 'false'],
  ['shr: far row one width later', 'far = b > bits(a)', 'far = b > bits(a) + 1n'],
  ['shr: no header_size', "if (r.far) E.quote.header_size", "if (false) E.quote.header_size"],
  ['and: size pass down to 0', "range(i + 1, h - 1n, c - 1n, 'column')", "range(i + 1, h - 1n, 0n, 'column')"],
  ['or: emission above the operand', 'min(c, w) - 1n', 'c - 1n'],
  ['xor: S at equal widths', ': iv(1n, max(1n, a - 1n));', ': iv(1n, a);'],
  ['compare: range down to 0', 'top ?? 0n', '0n'],
  ['names: quotient after remainder', "const [Q, R] = r.div ?? E.res.div, qv = name({ k: 'natural', v: Q }), rv = name({ k: 'natural', v: R })", "const [Q, R] = r.div ?? E.res.div, rv = name({ k: 'natural', v: R }), qv = name({ k: 'natural', v: Q })"],
  ['names: 0/n uses the divisor', "f: [zero, x]", 'f: [y, x]'],
  ['a formed none for a wrong kind', "value: none, route }", "value: name({ ...none }), route }"],
  ['a stop at hold keeps its hold', "rec.holds_released.push([w, c]);", ''],
  ['a stop at commit pays nothing back', "S?.after === 'hold'", "S?.after === 'commit'"],
  ['refused ruled call without its line', "e.refusedCall && def.rules", 'false'],
  ['rule: depth of the empty payload', "if (!isEmpty(v)) return fail('non-empty-payload');", "if (!isEmpty(v)) { k--; return fail('non-empty-payload'); }"],
  ['rule: depth of the payload reference', "obtained_reference: v.p.ref, reference: v.ref });\n        v = v.p; k++;", "obtained_reference: v.p.ref, reference: v.ref, payload_depth: k + 1 });\n        v = v.p; k++;"],
  ['rule: bound at the prefix before the call', 'bound_at_prefix: commits, parameter_position', 'bound_at_prefix: commits - 1, parameter_position'],
  ['rule: activation of the caller', 'const m = match(target, def.rules[i], i, args, na)', 'const m = match(target, def.rules[i], i, args, act)'],
  ['rule: payment missing for a bare none', 'argument_paid_event: g.paid', 'argument_paid_event: g.origin ? undefined : g.paid'],
  ['rule: discarded bindings lost', 'discarded_bindings: m.sub', 'discarded_bindings: []'],
  ['cuts outermost first', 'analyses.pop(); structure', 'analyses.shift(); structure'],
  ['cut lines after a failure', "P.failure = {", "while (analyses.length) { const a = analyses.pop(); structure('analysis-subject-cut', a.act, a.d, a.o, a.A); } P.failure = {"],
  ['sample after the run', 'sample = { debit: latest, available: [W, C] }', 'sample = { debit: latest, get available() { return [W, C]; } }'],
  ['pending frames of a call kept in its body', 'frames.pop(); return f.done;', "if (type !== 'argument') frames.pop(); return f.done;"],
];
fs.mkdirSync(dir, { recursive: true });
const starts = files.flatMap(f => fs.readFileSync(f, 'utf8').trimEnd().split('\n')).map(l => l.split('\t'));
const only = process.env.ONLY;               // ONLY: a text that the name of the fault must contain
for (let i = Number(part); i < F.length; i += Number(parts)) {
  if (only && i && !F[i][0].includes(only)) continue;
  const [name, a, b] = F[i]; if (a && src.split(a).length !== 2) { console.log('NOT PLANTED (' + (src.split(a).length - 1) + ' places)', name); continue; }
  const p = `${dir}/fault-${i}.mjs`; fs.writeFileSync(p, a ? src.replace(a, () => b) : src); const { evaluate } = await import(pathToFileURL(p)); let n = 0, first = '';
  for (const [o, code, dig, , t] of starts) { let r; try { r = evaluate(t, o); } catch (e) { r = { code: 9, out: '' }; } if (r.code !== Number(code) || createHash('sha256').update(r.out).digest('hex') !== dig) { n++; first ||= t.match(/"start":"([^"]*)"/)?.[1]; } }
  console.log(`${n ? 'noticed' : a ? 'NOT NOTICED' : 'silent, as it must be'}\t${n} of ${starts.length}\t${name}`);
}
