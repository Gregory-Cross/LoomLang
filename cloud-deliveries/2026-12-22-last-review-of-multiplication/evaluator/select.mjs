// Picks from prediction files the starts whose record contains a text. Usage: node select.mjs TEXT FILES
import fs from 'node:fs'; import { evaluate } from './e4.mjs';
for (const f of process.argv.slice(3)) for (const l of fs.readFileSync(f, 'utf8').trimEnd().split('\n')) { const [o, , , , t] = l.split('\t'); if (evaluate(t, o).out.includes(process.argv[2])) console.log(l); }
