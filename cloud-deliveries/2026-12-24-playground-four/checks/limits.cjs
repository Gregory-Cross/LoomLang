// node limits.cjs LOOM.js EVALUATOR   Starts that meet the browser's own limits, beside the reference evaluator.
// The reference needs minutes for a million digits. So LOOM.js is read with its limit of 1,000,000 digits set to 1,000,
// and the numbers here are a thousandth of what they stand for. The order of the refusals doesn't depend on that.
"use strict";
const S = require("./sides.cjs"), path = require("node:path");
const [loom, evaluator] = process.argv.slice(2), fs = require("node:fs"), os = require("node:os");
const small = path.join(fs.mkdtempSync(path.join(os.tmpdir(), "loom-")), "loom.js"), whole = fs.readFileSync(loom, "utf8");
if (whole.split("= 1000000n;").length !== 2) throw new Error("the limit is not where it was");
fs.writeFileSync(small, whole.replace("= 1000000n;", "= 1000n;"));
const Loom = require(small);
const raw = (d) => Buffer.from(JSON.stringify(d, (_, v) => (typeof v === "bigint" ? JSON.rawJSON(v.toString()) : v)));
const start = (name, pool, input, definitions, W, C, schedule = "no-external-interruption", profile = "a4-pair") => [name, raw({
  batch: "limit", start: "s", context: { admission: "A", admission_map: "M", build: "B", descriptors: { canonical: "K0", hash: "H0", profile }, export: "b", program: "P", schedule, scope: "serial-root" },
  pool, admissions: { h: input }, offered: ["h"], builtin_pool: [], grant: { W, C }, declarations: [], program: { entry: "d", definitions }, selection: ["d", "n", 1] })];
const two = (op, first) => ({ d: { parameters: ["x"], root: "n", sites: { n: ["prim", op, first ? ["b", "a"] : ["a", "b"]], a: ["local", "d.x"], b: ["literal", "y"] } } });
const big = (n) => (1n << BigInt(n)) - 1n, W = 10n ** 15n;
const hold = { selection: ["d", "n", 1], after: "hold", cause: "test" };
const loop = (op) => ({ d: { parameters: ["x"], root: "n", sites: { n: ["call", "f", ["a", "b"]], a: ["local", "d.x"], b: ["literal", "one"] } },
  f: { parameters: ["m", "s"], root: "k", sites: { k: ["case_of", "c", "order", [[2, "again"]], "end"], c: ["prim", "compare", ["i", "z"]], i: ["local", "f.m"], z: ["literal", "zero"], end: ["local", "f.s"],
    again: ["call", "f", ["less", "more"]], less: ["prim", "sub", ["j", "o"]], j: ["local", "f.m"], o: ["literal", "one"], more: ["prim", op, ["t", "p"]], t: ["local", "f.s"], p: ["literal", "one"] } } });
const cases = [
  start("product of 600 and 600 digits, C = 10", { x: big(600), y: big(600) - 1n }, "x", two("mul"), W, 10n),
  start("the same, ordered stop at hold, C ample", { x: big(600), y: big(600) - 1n }, "x", two("mul"), W, 10n ** 9n, hold),
  start("1,100 digits divided by 5, C = 10", { x: big(1100), y: 5 }, "x", two("divmod"), W, 10n),
  start("1,100 digits and 7, C = 1", { x: big(1100), y: 7 }, "x", two("and"), W, 1n),
  start("1,100 digits and 7, C ample: answer 7", { x: big(1100), y: 7 }, "x", two("and"), W, 10n ** 9n),
  start("1,100 digits divided by itself minus 1, C ample: a short quotient", { x: big(1100), y: big(1100) - 1n }, "x", two("divmod"), W, 10n ** 9n),
  start("1 shifted left by 1,001, C = 1", { x: 1, y: 1001 }, "x", two("shl"), W, 1n),
  start("1 shifted left by 900, C ample", { x: 1, y: 900 }, "x", two("shl"), W, 10n ** 9n),
  start("loop, 12,000 turns of mul: more than 100,000 steps", { n: 12000, one: 1, zero: 0 }, "n", loop("mul"), W, 10n ** 9n),
  start("loop, 12,000 turns of add on a4-pair", { n: 12000, one: 1, zero: 0 }, "n", loop("add"), W, 10n ** 9n),
  start("the same loop of add on a3b-pair", { n: 12000, one: 1, zero: 0 }, "n", loop("add"), W, 10n ** 9n, undefined, "a3b-pair"),
];
(async () => {
  await null;
  const refs = await Promise.all(cases.map(([, b]) => S.launch(evaluator, b, "ordinary")));
  let bad = 0;
  cases.forEach(([name, b], i) => {
    const t = performance.now(); let mine;
    try { mine = S.ours(Loom, b, "ordinary"); } catch (e) { mine = { kind: `crashed: ${e.message}` }; }
    const ms = Math.round(performance.now() - t), code = refs[i].code;
    let say = (x) => x.kind === "run" ? S.text(x.outcome).slice(0, 60) + `, ${x.steps.length} steps` : x.kind + (x.why ? ` (${x.why})` : "");
    // The record of a million digits is not parsed: its last line is enough here.
    const last = refs[i].out.trimEnd().split("\n").at(-1), p = code === 0 ? S.parse(last.length < 1e7 ? last : "{}").projection ?? {} : {};
    delete p.later_readable_state; delete p.public_actions;
    const ref = code === 0 ? `${S.text(p).slice(0, 60)}, ${refs[i].out.split("\n").filter((l) => l.includes('"kind":"private-event"')).length} steps` : `broke off (${code})`;
    const same = say(mine) === ref; if (!same) bad++;
    console.log(`${same ? "same     " : "DIFFERENT"} ${name}\n    playground: ${say(mine)}   [${ms} ms with the comparison's own work]\n    reference:  ${ref}`);
  });
  console.log(`${cases.length} starts, ${bad} different`);
})();
