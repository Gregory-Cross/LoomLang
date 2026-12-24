// node compare.cjs LOOM.js EVALUATOR SET [--name N]   SET: a folder of *.json, a .jsonl of documents, or several joined by ","
// Runs every document under both observers on both sides and counts the differences by kind.
"use strict";
const fs = require("node:fs"), path = require("node:path"), os = require("node:os");
const S = require("./sides.cjs");
const [loom, evaluator, set, title = "set"] = process.argv.slice(2);
const Loom = require(path.resolve(loom));
const docs = [];
for (const s of set.split(",")) {
  if (s.endsWith("byte-cases.json")) { const d = S.parse(fs.readFileSync(s, "utf8")); for (const x of [...d.reports, ...d.interruptions]) docs.push([`${s}:${x.offer.start}`, Buffer.from(JSON.stringify(x.offer, (_, v) => typeof v === "bigint" ? JSON.rawJSON(v.toString()) : v))]); }
  else if (s.endsWith(".jsonl")) { const raw = fs.readFileSync(s); let from = 0; for (let i = 0; i < raw.length; i++) if (raw[i] === 10) { docs.push([`${path.basename(s)}:${docs.length + 1}`, raw.subarray(from, i + 1)]); from = i + 1; } }
  else for (const f of fs.readdirSync(s).sort()) if (f.endsWith(".json")) docs.push([f, fs.readFileSync(path.join(s, f))]);
}
(async () => {
  const kinds = {}, ends = {}, rows = {}; let runs = 0, same = 0, steps = 0, next = 0;
  const jobs = docs.flatMap(([n, b]) => ["ordinary", "linked-exact"].map((o) => [n, b, o]));
  const worker = async () => {
    while (next < jobs.length) {
      const [n, b, o] = jobs[next++];
      const ref = S.theirs(await S.launch(evaluator, b, o));
      let mine; try { mine = S.ours(Loom, b, o); } catch (e) { mine = { kind: `playground crashed ${e.name}: ${e.message}` }; }
      const d = S.differences(mine, ref);
      runs++; ends[ref.kind === "run" ? Object.keys(ref.outcome).find((k) => ["result", "stop", "failure"].includes(k)) + (ref.outcome.stop ? ref.outcome.stop.axis ? ` ${ref.outcome.stop.axis}` : " ordered" : "") : ref.kind] ??= 0;
      ends[ref.kind === "run" ? Object.keys(ref.outcome).find((k) => ["result", "stop", "failure"].includes(k)) + (ref.outcome.stop ? ref.outcome.stop.axis ? ` ${ref.outcome.stop.axis}` : " ordered" : "") : ref.kind]++;
      for (const s of ref.steps ?? []) { steps++; const r = `${s.op}${s.row ? ` ${s.row}` : ""}`; rows[r] = (rows[r] ?? 0) + 1; }
      if (!d.length) same++;
      for (const [k, w, x, y] of d) { (kinds[k] ??= []).push([n, o, w, x, y]); }
    }
  };
  await Promise.all(Array.from({ length: Number(process.env.JOBS ?? os.cpus().length) }, worker));
  console.log(`${title}: ${docs.length} documents, ${runs} runs, ${steps} steps; the same ${same}, different ${runs - same}`);
  console.log(`  endings of the reference: ${Object.entries(ends).sort().map(([k, v]) => `${k} ${v}`).join(", ")}`);
  if (process.env.ROWS) console.log(`  steps by row: ${Object.entries(rows).sort().map(([k, v]) => `${k} ${v}`).join(", ")}`);
  for (const [k, v] of Object.entries(kinds)) { console.log(`  DIFFERENT ${k}: ${v.length} runs`); for (const x of v.slice(0, Number(process.env.SHOW ?? 3))) console.log(`    ${x[0]} ${x[1]} ${x[2]}\n      playground ${x[3]}\n      reference  ${x[4]}`); }
  process.exitCode = same === runs ? 0 : 1;
})();
