// The rows that the page's own count gives for a start: node rows.cjs PLAYGROUND START.json
const { resolve } = require("node:path"), { readFileSync } = require("node:fs");
const at = resolve(process.argv[2]), Loom = require(at + "/loom.js"), { Count } = require(at + "/alive.js");
const { run } = Loom.admit(Loom.readStart(readFileSync(process.argv[3], "utf8"))); const c = new Count(run);
for (let e; (e = run.next()); ) c.take(e);
const of = (w) => ({ peak: [w.peak, w.peakAt], rows: w.rows.asked.map((a, i) => [w.rows.values[i], w.rows.calls[i], w.rows.names[i], a]) });
console.log(JSON.stringify({ stays: of(c.stays), goes: of(c.goes), end: run.outcome.kind }));
