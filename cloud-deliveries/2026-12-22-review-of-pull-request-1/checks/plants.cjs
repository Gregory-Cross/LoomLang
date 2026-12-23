/* Plants one fault at a time in a copy of loom.js and says which sets of starts notice it.
 *   node plants.cjs LOOM_JS e3.jsonl UNNOTICED_DIR starts.jsonl random.jsonl
 * A fault is noticed when some compared point changes from the unchanged loom.js, which on all these
 * starts gives the reference's answer (compare.cjs). Each text to replace must occur exactly once. */
"use strict";
const fs = require("node:fs"), path = require("node:path"), Module = require("node:module");
const { subject, difference } = require("./compare.cjs");
const [file, e3, dir, own, random] = process.argv.slice(2), source = fs.readFileSync(file, "utf8");
const load = (text) => { const m = new Module("planted"); m._compile(text, path.resolve(file)); return m.exports; };
const lines = (f) => fs.readFileSync(f, "utf8").trimEnd().split("\n").map((l) => { const s = JSON.parse(l); return { name: s.name, bytes: s.base64 ? Buffer.from(s.base64, "base64") : Buffer.from(s.text) }; });
const all = lines(e3), sets = {
  "E3 files": all.filter((s) => /^(derived|gaps|mixed|prices)\//.test(s.name)), "byte-cases + suite a3b": all.filter((s) => !/^(derived|gaps|mixed|prices)\//.test(s.name)),
  unnoticed: fs.readdirSync(dir).filter((f) => f.endsWith(".json")).map((f) => ({ name: f, bytes: fs.readFileSync(`${dir}/${f}`) })), "own starts": lines(own), random: lines(random) };
const A = "author: ", plants = [
  [A + "get reads the field before", "x.fields[Number(y.value)]", "x.fields[Math.max(0, Number(y.value) - 1)]", "GetSecondField"],
  [A + "observer ignores the visit", "selection.site === site && selection.visit === visit", "selection.site === site && !this.sample", "SelectVisit2"],
  [A + "screen without compare", '[...PRIMITIVES, "get", "length"].includes(site.op)', '["add", "sub", "get", "length"].includes(site.op)', "CompareAnalysis"],
  [A + "screen without get", '[...PRIMITIVES, "get", "length"]', '[...PRIMITIVES, "length"]', "GetAnalysis"],
  [A + "screen without length", '[...PRIMITIVES, "get", "length"]', '[...PRIMITIVES, "get"]', "LengthAnalysis"],
  [A + "screen does not follow calls", 'if (site.op === "call") reached.add(site.target);', "", "CalledAnalysis"],
  [A + "screen looks at every definition", "new Set([start.program.entry])", "new Set(start.program.definitions.values())", "UncalledAnalysis"],
  [A + "screen stops before the open head", "last < 0 ? undefined : last + 1", "last < 0 ? undefined : last", "FirstOpenRule"],
  [A + "screen goes past the open head", "last < 0 ? undefined : last + 1", "undefined", "AfterOpenRule"],
  [A + "bare pattern fits any content", 'return value.kind === "tuple" && value.fields.length === 0 ? env : null', "return env", "BareChildNumber"],
  [A + "bare pattern fits any tuple", 'value.kind === "tuple" && value.fields.length === 0 ? env', 'value.kind === "tuple" ? env', "BareChildTuple"],
  [A + "count zero is uncovered", "BigInt(covered) < count)", "BigInt(covered) < count || count === 0n)", "NoCases"],
  ["add costs one more", 'const passes = ["measure and write the answer", 2n * (m + 1n)]', 'const passes = ["measure and write the answer", 2n * (m + 1n) + 1n]'],
  ["tuple price forgets the header", '["the tuple itself", 1n]], j + 1n', '["the tuple itself", 1n]], j'],
  ["compare swaps less and greater", "? 0n : x.value === y.value ? 1n : 2n", "? 2n : x.value === y.value ? 1n : 0n"],
  ["work is not checked first", 'if (this.work < work) return stop("refused", { kind: "stop", axis: "work" });', 'if (known !== null && this.construction < known) return stop("refused", { kind: "stop", axis: "construction" });\n      if (this.work < work) return stop("refused", { kind: "stop", axis: "work" });'],
  ["refused step is paid", 'if (this.construction < construction) return stop(', 'if (this.construction < construction) this.work -= work; if (this.construction < construction) return stop('],
  ["hold stop keeps the debit", 'if (interrupt === "hold") return', 'if (interrupt === "hold") this.work -= work; if (interrupt === "hold") return'],
  ["sample after the end only", "available: event.after }", "available: before }"],
  ["equal values are not shared", "if (found) return { value: found, reused: true };", "if (found) return { value: found, reused: false };"],
  ["possible size of sub one too low", "range(1n, max(1n, a - 1n))", "range(1n, max(1n, a - 2n))"],
  ["branch by position, not number", "a.number === value.number", "a.binder.written.endsWith(`b${value.number}`)"],
  ["another choice runs else", "if (mine) return this.go", "if (site.otherwise) return this.go"],
  ["branch binds the case, not its content", "bind(env, arm.binder, value.payload)", "bind(env, arm.binder, value)"],
  ["last fitting rule", "const env = rule.patterns.reduce((e, p, k)", "if (target.rules.slice(i + 1).some((s) => s.patterns.every((p, k) => match(p, operands[k], { up: null })))) continue;\n        const env = rule.patterns.reduce((e, p, k)"],
  ["pattern ignores the choice name", "value.choice !== pattern.choice || value.number", "value.number"],
  ["arguments reversed in a failure", "arguments: operands });", "arguments: [...operands].reverse() });"],
  ["count fault per root, not per path", "for (const child of entry.children) total +=", "for (const child of new Set(entry.children)) total +="],
  ["shared operand visited once", "if (count < site.operands.length) return", "if (count < new Set(site.operands).size) return"],
  ["duplicate branch not counted", 'if (taken.has(number)) add("admission", "duplicate-branch-number", locus, extras);', ""],
];
const base = load(source), want = {};
const see = (Loom, s, o) => subject(Loom, s.bytes, o);
for (const [k, set] of Object.entries(sets)) want[k] = set.map((s) => ["ordinary", "linked-exact"].map((o) => see(base, s, o)));
let bad = 0;
console.log(["planted fault", ...Object.keys(sets).map((k) => `${k} (${sets[k].length})`), "its own start"].join("\t"));
for (const [title, from, to, mine] of plants) {
  if (source.split(from).length !== 2) { console.log(`${title}\tTEXT NOT FOUND ONCE`); bad++; continue; }
  const L = load(source.replace(from, () => to)), cells = []; let ownSeen = "";
  for (const [k, set] of Object.entries(sets)) {
    const seen = set.filter((s, i) => ["ordinary", "linked-exact"].some((o, j) => difference(see(L, s, o), want[k][i][j]))).map((s) => s.name);
    cells.push(seen.length); if (k === "unnoticed" && mine) { ownSeen = seen.includes(`${mine}.json`) ? `${mine}: noticed` : `${mine}: NOT NOTICED`; if (!seen.includes(`${mine}.json`)) bad++; }
  }
  if (title.startsWith(A) ? cells[0] && !/get reads|ignores/.test(title) : !(cells[3] + cells[4])) bad++;
  console.log([title, ...cells, ownSeen].join("\t"));
}
process.exit(bad ? 1 : 0);
