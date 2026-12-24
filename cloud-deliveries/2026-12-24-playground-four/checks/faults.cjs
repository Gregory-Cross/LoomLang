// node faults.cjs PLAYGROUND EVALUATOR E4_STARTS DRAWN   Eleven faults, one at a time, in a copy of the engine. Which check notices each?
"use strict";
const fs = require("node:fs"), path = require("node:path"), os = require("node:os"), { promisify } = require("node:util"), run = promisify(require("node:child_process").execFile);
const [folder, evaluator, set, drawn] = process.argv.slice(2), whole = fs.readFileSync(path.join(folder, "loom.js"), "utf8");
const faults = [
  ["shortcut", "a call that waits inside an operation is handed over too", `(waiting?.kind==="call" ||`, `(waiting?.kind==="operands" || waiting?.kind==="call" ||`],
  ["shortcut", "a handed-over call forgets what waits behind it", "frame = site.op === \"entry\" ? null : tail ? waiting :", "frame = site.op === \"entry\" ? null : tail ? waiting?.up?.up ?? null :"],
  ["shortcut", "the certificate goes by the grant, not by what is left", "quote(site.op, operands, this.work)", 'quote(site.op, operands, this.start.grant.get("W"))'],
  ["shortcut", "the certificate one width too early", "b>=bits(remainingWork)+2n", "b>=bits(remainingWork)+1n"],
  ["shortcut", "0 shifted left is taken for any number", 'op==="shl") {\n        if(x.value===0n){', 'op==="shl") {\n        if(false){'],
  ["shortcut", "the border between near and far", "near=b<=bits(a)", "near=b<bits(a)"],
  ["shortcut", "only the standing zero counts as divisor 0", "if (y.value===0n) return this.form(tuple([this.zero,x]))", "if (y===this.zero) return this.form(tuple([this.zero,x]))"],
  ["shortcut", "the limit of the page before the refusals", "    if (this.construction < construction) return stop(", '    if (construction > E4_BITS) return stop("incomplete", { kind: "incomplete", cause: "" });\n      if (this.construction < construction) return stop('],
  ["other", "remainder named before the quotient", "const q=this.form(natural(x.value/y.value)).value;\n          const r=this.form(natural(x.value%y.value)).value;", "const r=this.form(natural(x.value%y.value)).value;\n          const q=this.form(natural(x.value/y.value)).value;"],
  ["other", "possible sizes of a product with a factor of one digit", "set(1n,m):", "set(m,m+1n):"],
  ["other", "the counters of a shift to the right by both widths", "T=4n*bits(2n*(a+2n));gamma=near", "T=4n*bits(2n*(a+b+2n));gamma=near"],
];
const ask = async (args) => { try { return [0, (await run("node", args, { maxBuffer: 1 << 28, timeout: 100000 })).stdout]; } catch (e) { return [1, `${e.stdout}${e.stderr}`]; } };
const checks = (loom) => Promise.all([ask([path.join(folder, "test/edition4.mjs"), loom]), ask([path.join(__dirname, "compare.cjs"), loom, evaluator, set]), ask([path.join(__dirname, "compare.cjs"), loom, evaluator, drawn])]);
(async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "fault-")); let missed = 0;
  const say = (name, r) => { const seen = r.map(([c, o], i) => (c ? `${["edition4.mjs", "set of edition 4", "60 drawn"][i]} ${i ? /different (\d+)/.exec(o)?.[1] ?? "broke off" : (o.match(/^x /gm) ?? ["broke off"]).length}` : `${["edition4.mjs", "set of edition 4", "60 drawn"][i]} -`)); console.log(`${name}: ${seen.join(", ")}`); return r.some(([c]) => c); };
  if (say("no fault", await checks(path.join(folder, "loom.js")))) throw new Error("the engine without a fault fails");
  await Promise.all([0, 1, 2, 3].map(async (w) => { for (const [i, [kind, name, a, b]] of faults.entries()) {
    if (i % 4 !== w) continue;
    if (whole.split(a).length !== 2) throw new Error(`fault ${i + 1} has no single place`);
    const f = path.join(dir, `f${i}.js`); fs.writeFileSync(f, whole.replace(a, () => b));
    if (!say(`${i + 1}. ${kind}: ${name}`, await checks(f))) missed++;
  } }));
  console.log(`${faults.length} faults, ${missed} missed`); process.exitCode = missed ? 1 : 0;
})();
