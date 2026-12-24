// node edge.cjs LOOM.js   The page's true limits, just below and just above, and what a run holds in memory. No reference: worked out by hand.
"use strict";
const Loom = require(require("node:path").resolve(process.argv[2])); let bad = 0;
const doc = ({ pool, input, definitions, W = 10n ** 15n, C = 10n ** 15n }) => JSON.stringify({ batch: "e", start: "s", context: { admission: "A", admission_map: "M", build: "B", descriptors: { canonical: "K0", hash: "H0", profile: "a4-pair" }, export: "b", program: "P", schedule: "no-external-interruption", scope: "serial-root" },
  pool, admissions: { h: input }, offered: ["h"], builtin_pool: [], grant: { W, C }, declarations: [], program: { entry: "d", definitions }, selection: ["d", "r", 1] }, (_, v) => (typeof v === "bigint" ? JSON.rawJSON(String(v)) : v));
function run(name, d, want) {
  const t = performance.now(), { run: r } = Loom.admit(Loom.readStart(doc(d))), t1 = performance.now(); let slow = 0;
  for (let a = performance.now(); r.next();) { const b = performance.now(); slow = Math.max(slow, b - a); a = b; }
  const o = r.outcome, got = `${o.kind}${o.axis ? " " + o.axis : ""}, ${r.events.length} steps`, ok = got.startsWith(want); if (!ok) bad++;
  global.gc?.();
  console.log(`${ok ? "=" : "x"} ${name}: ${got}${o.cause ? ` (${o.cause})` : ""}${ok ? "" : ", not " + want}; read ${Math.round(t1 - t)} ms, run ${Math.round(performance.now() - t1)} ms, slowest step ${Math.round(slow)} ms, ${Math.round((process.memoryUsage().heapUsed) / 1e6)} MB held`);
  return r;
}
// f(i): one turn is compare, two reads, the call, sub, two reads: 7 steps. `extra` literals in a tuple around it.
const loop = (turns, extra) => ({ pool: { n: turns, zero: 0, one: 1 }, input: "n", definitions: {
  d: { parameters: ["x"], root: "r", sites: { r: ["tuple", ["c", ...Array.from({ length: extra }, (_, i) => "x" + i)]], c: ["call", "f", ["v"]], v: ["local", "d.x"], ...Object.fromEntries(Array.from({ length: extra }, (_, i) => ["x" + i, ["literal", "one"]])) } },
  f: { parameters: ["i"], root: "a", sites: { a: ["case_of", "k", "order", [[2, "g"]], "z"], k: ["prim", "compare", ["j", "o"]], j: ["local", "f.i"], o: ["literal", "zero"], z: ["literal", "zero"], g: ["call", "f", ["m"]], m: ["prim", "sub", ["l", "p"]], l: ["local", "f.i"], p: ["literal", "one"] } } } });
const base = run("a loop of two turns, to count", loop(2, 0), "result").events.length, turn = run("three turns", loop(3, 0), "result").events.length - base;
const turns = Math.floor((1000000 - base) / turn) + 2, pad = 1000000 - base - (turns - 2) * turn;
run("exactly 1,000,000 steps", loop(turns, pad), "result, 1000000 steps");
run("1,000,001 steps", loop(turns, pad + 1), "incomplete, 1000000 steps");
const two = (op, x, y, more = {}) => ({ pool: { x, y }, input: "x", definitions: { d: { parameters: ["p"], root: "r", sites: { r: ["prim", op, ["a", "b"]], a: ["local", "d.p"], b: ["literal", "y"] } } }, ...more });
run("an answer of 1,000,000 digits", two("shl", 1, 999999), "result, 4 steps");
run("an answer of 1,000,001 digits", two("shl", 1, 1000000), "incomplete, 4 steps");
run("the same with one construction too little", two("shl", 1, 1000000, { C: 1000000n }), "stop construction, 4 steps");
const wide = (1n << 1000004n) - 1n;
run("a shift whose price has more than a million digits, work too small", two("shl", 1, wide, { W: 1n << 1000003n }), "stop work, 4 steps");
run("the same, construction too small", two("shl", 1, wide, { W: 1n << 1000006n }), "stop construction, 4 steps");
if (process.argv[3]) run(`a loop without end, W of ${process.argv[3]} digits`, { ...loop(10n ** 9n, 0), W: 10n ** BigInt(process.argv[3]) }, "incomplete");
console.log(bad ? `${bad} wrong` : "all as worked out"); process.exit(bad ? 1 : 0);
