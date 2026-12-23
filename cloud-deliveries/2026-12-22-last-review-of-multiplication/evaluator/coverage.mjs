// Counts what the starts of a prediction file reach. Usage: node coverage.mjs FILES
import fs from 'node:fs'; import { evaluate } from './e4.mjs';
const n = new Map(), add = k => n.set(k, (n.get(k) ?? 0) + 1);
for (const f of process.argv.slice(2)) for (const l of fs.readFileSync(f, 'utf8').trimEnd().split('\n')) {
  const [o, , , , t] = l.split('\t'); if (o !== 'ordinary') continue; const r = evaluate(t, o); if (r.code) { add('exit 2'); continue; } const got = new Set();
  for (const x of r.out.trimEnd().split('\n')) { const e = JSON.parse(x);
    if (e.kind === 'private-event') { const q = e.fragments[0]?.e4_price?.route ?? e.event; got.add(`${q} : ${e.terminal.stop?.after ?? e.phase}`); if (e.fragments.some(z => z.work_certificate)) got.add('certified'); if (e.visit > 1) got.add('visit>1'); if (JSON.stringify(e.source).includes('Q-CaseNone')) got.add('bare none in source');
      const w = e.fragments.find(z => z.width_evidence)?.width_evidence; if (w) got.add('S/D ' + w.possible_widths.kind + '/' + w.deficit_image.kind + ' ' + w.classification + (e.requested[0] === null ? ' certified' : '')); if (e.source.operands?.length === 2 && e.source.operands[0].site.site === e.source.operands[1].site.site) got.add('shared operand');
      if (e.pending_arguments.length + (e.pending_primitives?.length ?? 0) + (e.pending_construction?.length ?? 0) > 2) got.add('3+ pending frames'); }
    if (e.kind === 'private-structure') { got.add(`${e.transition} ${e.selection?.kind ?? e.selection ?? ''}`); for (const j of e.rejected ?? []) got.add(`rejected ${j.failure.reason} depth ${j.failure.payload_depth}` + (j.discarded_bindings.length ? ' with bindings' : '')); for (const b of e.selected?.substitution ?? []) { got.add('substitution depth ' + b.payload_depth); if (b.argument_origin) got.add('rule binding of a bare none'); } }
  }
  got.forEach(add);
}
for (const [k, v] of [...n].sort()) console.log(String(v).padStart(7), k);
