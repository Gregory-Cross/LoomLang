// The 26 reports of E3's byte-cases.json and its 12 interruptions, with the profile changed to a4-pair where E3-d says the same.
import fs from 'node:fs'; import { evaluate, parse, ser } from './e4.mjs';
const d = parse(fs.readFileSync(process.argv[2], 'utf8').replace(/:(true|false)/g, ':"$1"').replace(/\\"/g, '\u0001').replace(/\\n/g, '\u0002')); let ok = 0, no = 0;
for (const r of d.get('reports')) {
  const want = r.get('expected_line').replaceAll('\u0001', '"').replaceAll('\u0002', '\n'), t = ser(r.get('offer')); if (want.includes('missing-operation-row')) { console.log('not applicable, a3a-pair only'); continue; }
  const got = evaluate(t.replace('a3b-pair', 'a4-pair').replace('a3a-pair', 'a4-pair'), r.get('observer')).out; if (got === want) ok++; else { no++; console.log('DIFFERENT', want, got); }
}
console.log('reports equal', ok, 'different', no);
