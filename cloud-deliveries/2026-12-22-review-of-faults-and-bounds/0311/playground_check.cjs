// The page's programs in the repository's playground, compared step by step with the evaluator's records.
// Usage: node playground_check.cjs LOOM.JS RUN_FOLDER PROGRAM_FOLDER [MISTAKE_FOLDER]   (RUN_FOLDER: output of "replay.py ... all")
const fs = require("fs"), path = require("path");
const [, , loom, runs, programs, mistakes] = process.argv; const Loom = require(path.resolve(loom));
const j = (x) => JSON.stringify(x, (_, v) => typeof v === "bigint" ? Number(v) : v);
let bad = 0;
for (const f of fs.readdirSync(programs).sort()) for (const obs of ["ordinary", "linked-exact"]) {
  const start = Loom.readStart(Loom.decode(fs.readFileSync(path.join(programs, f))));
  const { run } = Loom.admit(start, obs); while (run.next());
  const rows = fs.readFileSync(path.join(runs, f.replace(".json", `-${obs}.jsonl`)), "utf8").trim().split("\n").map((x) => JSON.parse(x));
  const theirs = rows.filter((r) => r.kind === "private-event").map((e) => [e.site, e.visit, e.requested, e.event_debit, e.settled]);
  const ours = run.events.map((e) => [e.site.name, e.visit, e.price, e.debit, e.after]);
  const p = rows.at(-1).projection, o = run.outcome;
  const v = o.kind === "result" ? { result: o.value.kind === "natural" ? Number(o.value.value) : Loom.show(o.value) } : { stop: { axis: o.axis } };
  if (obs === "linked-exact") Object.assign(v, { selected_debit: run.sample.debit, available: run.sample.available });
  const same = j(ours) === j(theirs) && Object.keys(v).every((k) => j(v[k]) === j(p[k])) && ("result" in v) === ("result" in p);
  bad += !same; console.log(same ? "same" : "DIFFERENT", f, obs, ours.length, "events", j(v));
}
if (mistakes) for (const f of fs.readdirSync(mistakes).filter((x) => /^m\d+\.json$/.test(x)).sort((a, b) => a.slice(1, -5) - b.slice(1, -5))) {
  try {
    const a = Loom.admit(Loom.readStart(Loom.decode(fs.readFileSync(path.join(mistakes, f)))), "linked-exact");
    console.log(f, a.refused ? "refused: " + a.refused.cause : "runs");
  } catch (e) { console.log(f, "message:", e.message.slice(0, 160)); }
}
process.exitCode = bad ? 1 : 0;
