// node second.mjs LOOM_JS < lines of start documents : ending and paid pair by main's second evaluator (the playground)
import { createRequire } from "node:module"; import { resolve } from "node:path"; import { readFileSync } from "node:fs";
const Loom = createRequire(import.meta.url)(resolve(process.argv[2]));
for (const l of readFileSync(0, "utf8").split("\n").filter(Boolean)) {
  try { const s = Loom.readStart(Loom.decode(Buffer.from(l + "\n"))), a = Loom.admit(s, "ordinary");
    if (a.refused) { console.log(JSON.stringify({ refused: a.refused.cause })); continue; }
    while (a.run.next()); const e = a.run.outcome, r = {};
    if (e.kind === "result") r.result = e.value.kind === "natural" ? String(e.value.value) : Loom.show(e.value); else r[e.kind] = e.axis ?? "x";
    r.paid = [s.grant.get("W") - a.run.work, s.grant.get("C") - a.run.construction].map(String); console.log(JSON.stringify(r));
  } catch (x) { console.log(JSON.stringify({ refused: x.message.slice(0, 150) })); } }
