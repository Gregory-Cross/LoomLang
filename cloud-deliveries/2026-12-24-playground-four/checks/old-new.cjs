// node old-new.cjs OLD.js NEW.js SET   Edition 3 on the old and the new engine, without a page: everything that a run holds and every message.
"use strict";
const fs = require("node:fs"), path = require("node:path"), S = require("./sides.cjs");
const [a, b, set] = process.argv.slice(2), Old = require(path.resolve(a)), New = require(path.resolve(b)); let runs = 0, same = 0, steps = 0; const bad = [];
const docs = [];
for (const s of set.split(",")) {
  if (s.endsWith("byte-cases.json")) { const d = S.parse(fs.readFileSync(s, "utf8")); for (const x of [...d.reports, ...d.interruptions]) docs.push([x.offer.start, Buffer.from(JSON.stringify(x.offer, (_, v) => typeof v === "bigint" ? JSON.rawJSON(v.toString()) : v))]); }
  else for (const f of fs.readdirSync(s).sort()) if (f.endsWith(".json")) docs.push([f, fs.readFileSync(path.join(s, f))]);
}
for (const [n, d] of docs) for (const o of ["ordinary", "linked-exact"]) {
  const x = S.ours(Old, d, o), y = S.ours(New, d, o); runs++; steps += x.steps?.length ?? 0;
  for (const z of [x, y]) for (const s of z.steps ?? []) delete s.certified;
  if (S.text(x) === S.text(y)) same++; else bad.push(`${n} ${o}: ${x.message ?? ""} -> ${y.message ?? ""}`);
}
console.log(`old and new engine: ${docs.length} documents, ${runs} runs, ${steps} steps; the same ${same}, different ${runs - same}`);
for (const x of bad) console.log(`  ${x}`);
