/*
 * Tests playground/alive.js, the count of what a run holds at once.
 *
 *     node alive.mjs                              small runs, worked out by hand
 *     node alive.mjs --reference EVALUATOR        and against docs/start/alive.py, which reads the evaluator's
 *                                                 records: the shelf, the page's examples and 200 drawn programs
 *     node alive.mjs --reference EVALUATOR --only drawn --draw 5000 --seed 7      one part alone: shelf, examples or drawn
 *     ... --keep FOLDER                           also write each start there, with the tool's two peaks
 *
 * Against the tool every step is compared in its four numbers, both ways, and
 * then the peak and its step. Exit code 0: no difference.
 */
import { spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const Loom = require("../loom.js");
const { Count } = require("../alive.js");
const examples = require("../examples.js");
const flag = (name, otherwise) => (process.argv.includes(name) ? process.argv[process.argv.indexOf(name) + 1] : otherwise);
const repository = fileURLToPath(new URL("../../", import.meta.url));
let wrong = 0;

function count(text, limit) {
  const { run, refused } = Loom.admit(Loom.readStart(text));
  if (refused) return null;
  const counted = new Count(run, limit);
  for (let event; (event = run.next()); ) counted.take(event);
  return { run, counted };
}
const document = (definitions, { W = 1000, C = 100, profile = "a4-pair", pool = { seven: 7, zero: 0, one: 1, three: 3 } } = {}) => {
  const used = new Set(["seven", ...Object.values(definitions).flatMap(({ sites }) => Object.values(sites).filter(([op]) => op === "literal").map(([, name]) => name))]);
  return JSON.stringify({
    batch: "alive", start: "one", context: { admission: "A0", admission_map: "M0", build: "B0", descriptors: { canonical: "K0", hash: "H0", profile }, export: "b", program: "P0", schedule: "no-external-interruption", scope: "serial-root" },
    pool: Object.fromEntries(Object.entries(pool).filter(([name]) => used.has(name))), admissions: { input: "seven" }, offered: ["input"], grant: { W, C }, declarations: [],
    program: { entry: "main", definitions }, selection: ["main", Object.keys(definitions.main.sites)[0], 1], builtin_pool: [],
  });
};

// ------------------------------------------------------------------ by hand
// The sum at each step that asks for something: a waiting caller stays, and it goes.

const x = ["local", "main.x"];
const HAND = [
  ["a shared number, in a pair twice, after its first pair", {
    main: { parameters: ["x"], root: "t", sites: { t: ["let", "p", "u"], p: ["tuple", ["s", "x3"]], s: ["prim", "add", ["x1", "x2"]], x1: x, x2: x, x3: x, u: ["let", "g", "e"], g: ["get", "rt", "z"], rt: ["local", "main.t"], z: ["literal", "zero"], e: ["tuple", ["u1", "u2"]], u1: ["local", "main.u"], u2: ["local", "main.u"] } },
  }, [1, 5, 8, 11], [1, 5, 8, 11]],
  ["held by a waiting call; g in last place of f", {
    main: { parameters: ["x"], root: "a", sites: { a: ["let", "o", "e"], o: ["tuple", ["x1"]], x1: x, e: ["tuple", ["c", "x2"]], c: ["call", "f", ["ra"]], ra: ["local", "main.a"], x2: x } },
    f: { parameters: ["y"], root: "c", sites: { c: ["call", "g", ["p"]], p: ["tuple", ["y1", "y2"]], y1: ["local", "f.y"], y2: ["local", "f.y"] } },
    g: { parameters: ["z"], root: "t", sites: { t: ["get", "r", "n"], r: ["local", "g.z"], n: ["literal", "zero"] } },
  }, [1, 3, 6, 9, 11, 6], [1, 3, 6, 9, 6]],
  ["a call in last place of a let and a branch", {
    main: { parameters: ["x"], root: "t", sites: { t: ["let", "p", "k"], p: ["tuple", ["x1", "x2", "x3"]], x1: x, x2: x, x3: x, k: ["case_of", "c", "option", [[1, "g"]], "x5"], c: ["case", "option", 1, "x4"], x4: x, x5: x, g: ["call", "g", ["rp"]], rp: ["local", "main.k.b0"] } },
    g: { parameters: ["y"], root: "c", sites: { c: ["call", "h", ["y1"]], y1: ["local", "g.y"] } },
    h: { parameters: ["z"], root: "p", sites: { p: ["tuple", ["z1", "z2"]], z1: ["local", "h.z"], z2: ["local", "h.z"] } },
  }, [1, 5, 7, 9, 11, 14], [1, 5, 7, 4]],
  ["a rule's variable beside the hidden parameter", {
    main: { parameters: ["x"], root: "r", sites: { r: ["call", "k", ["c"]], c: ["case", "option", 1, "o"], o: ["tuple", ["x1"]], x1: x } },
    k: { parameters: ["p"], rules: [{ patterns: [["con", "option", 1, [["var", "v"]]]], body: "t" }, { patterns: [["var", "z"]], body: "e" }], sites: { t: ["tuple", ["v1", "m"]], m: ["call", "m", ["v2"]], v1: ["local", "k.r0.v"], v2: ["local", "k.r0.v"], e: ["local", "k.r1.z"] } },
    m: { parameters: ["w"], root: "p", sites: { p: ["tuple", ["w1", "w2"]], w1: ["local", "m.w"], w2: ["local", "m.w"] } },
  }, [1, 3, 5, 7, 11, 14, 13], [1, 3, 5, 9, 12, 11]],
  ["a remainder that outlives its pair; the first answer waits", {
    main: { parameters: ["x"], root: "r", sites: { r: ["let", "d", "e"], d: ["let", "q", "g"], q: ["prim", "divmod", ["s", "t"]], s: ["prim", "add", ["x1", "x2"]], x1: x, x2: x, t: ["literal", "three"], g: ["get", "rd", "n"], rd: ["local", "main.d"], n: ["literal", "one"], e: ["prim", "add", ["c1", "c2"]], c1: ["call", "f", ["r1"]], c2: ["call", "f", ["r2"]], r1: ["local", "main.r"], r2: ["local", "main.r"] } },
    f: { parameters: ["y"], root: "s", sites: { s: ["prim", "add", ["y1", "y2"]], y1: ["local", "f.y"], y2: ["local", "f.y"] } },
  }, [1, 5, 13, 6, 9, 10, 13, 13], [1, 5, 13, 6, 9, 10, 13, 13]],
];
function say(name, got, want) {
  const ok = JSON.stringify(got) === JSON.stringify(want);
  if (!ok) wrong++;
  console.log(`${ok ? "agrees" : "WRONG "}  ${name}: ${JSON.stringify(got)}${ok ? "" : `, by hand ${JSON.stringify(want)}`}`);
}
const asking = (way) => way.rows.asked.flatMap((asked, i) => (asked ? [way.sum(i)] : []));
const empty = (way) => [way.now.values, way.now.calls, way.now.names, way.owners.size];
for (const [name, definitions, stays, goes] of HAND) {
  const { counted } = count(document(definitions));
  say(name, [asking(counted.stays), asking(counted.goes)], [stays, goes]);
  say("  nothing is left at the end", [empty(counted.stays), empty(counted.goes)], [[0, 0, 0, 0], [0, 0, 0, 0]]);
}
{
  // 14 needs 4 digits and only 3 are left: the request isn't counted.
  const { run, counted } = count(document(HAND[0][1], { C: 3 }));
  say("  what the page calls it: running, stopped", [counted.heading(null), counted.heading(run.outcome)], ["Peak so far", "Peak up to where the run stopped"]);
  say("a step that is not covered", [run.outcome.axis, asking(counted.stays), counted.stays.peak], ["construction", [1], 1]);
}
{
  // f(n) = f(n), and f(n) = let r = f(n) in r: the same steps and prices, 3 and 99.
  const pair = (sites) => ({ main: { parameters: ["x"], root: "go", sites: { go: ["call", "f", ["a"]], a: x } }, f: { parameters: ["n"], root: Object.keys(sites)[0], sites } });
  const again = { again: ["call", "f", ["m"]], m: ["local", "f.n"] };
  const peaks = [again, { r: ["let", "again", "end"], ...again, end: ["local", "f.r"] }].map((sites) => count(document(pair(sites), { W: 100, C: 0 })).counted).flatMap(({ stays, goes }) => [stays.peak, goes.peak]);
  say("same steps, other peaks", peaks, [3, 1, 99, 97]);
}
{
  const { run, counted } = count(document(HAND[1][1]), 7);
  say("  what the page calls it: past the limit, and a whole run", [counted.heading(run.outcome), count(document(HAND[1][1])).counted.heading(run.outcome)], ["Peak so far", "Peak"]);
  say("a limit of 7 steps", [run.events.length, counted.steps, counted.full, counted.stays.peak, counted.stays.peakAt], [14, 7, true, 6, 5]);
}

// ------------------------------------------------------------- drawn programs
// Every definition may call itself or a later one; the allowance ends what would not end.

function draw(random) {
  const pick = (list) => list[Math.floor(random() * list.length)];
  const names = ["main", "f", "g", "h"];
  const definitions = {};
  names.forEach((d, at) => {
    const sites = {};
    let next = 0;
    let left = 14;
    const put = (site) => { sites[`s${next}`] = site; return `s${next++}`; };
    const leaf = (scope) => (random() < 0.7 ? put(["local", pick(scope)]) : put(["literal", pick(["zero", "one", "three", "pair"])]));
    function expression(depth, scope, last) {
      if (depth === 0 || left-- <= 0) return leaf(scope);
      const part = () => expression(depth - 1, scope, false);
      const kind = pick(last ? ["let", "let", "case_of", "case_of", "call", "call", "call", "tuple"] : ["tuple", "tuple", "prim", "prim", "case", "get", "length", "let", "case_of", "call", "leaf"]);
      if (kind === "tuple") return put(["tuple", Array.from({ length: Math.floor(random() * 4) }, part)]);
      if (kind === "prim") return put(["prim", pick(["add", "sub", "mul", "divmod", "compare", "xor", "shr"]), [part(), part()]]);
      if (kind === "case") return put(["case", "option", 1, part()]);
      if (kind === "get") return put(["get", part(), part()]);
      if (kind === "length") return put(["length", part()]);
      if (kind === "call") {
        const target = pick(names.slice(Math.max(1, at)));
        return put(["call", target, target === "h" ? [part()] : [part(), part()]]);
      }
      if (kind === "let") {
        const name = `s${next++}`;
        const first = part();
        sites[name] = ["let", first, expression(depth - 1, [...scope, `${d}.${name}`], last)];
        return name;
      }
      if (kind === "case_of") {
        const name = `s${next++}`;
        const subject = random() < 0.6 ? put(["case", "option", 1, part()]) : put(["prim", "compare", [part(), part()]]);
        const choice = sites[subject][0] === "case" ? "option" : "order";
        const arm = pick([0, 1, 1]);
        sites[name] = ["case_of", subject, choice, [[arm, expression(depth - 1, [...scope, `${d}.${name}.b0`], last)]], expression(depth - 1, scope, last)];
        return name;
      }
      return leaf(scope);
    }
    if (d === "h") {
      const rules = [
        { patterns: [["con", "option", 1, [["var", "v"]]]], body: expression(3, ["h.r0.v"], true) },
        random() < 0.8 ? { patterns: [["var", "w"]], body: expression(2, ["h.r1.w"], true) } : { patterns: [["con", "order", 1, []]], body: put(["literal", "zero"]) },
      ];
      definitions.h = { parameters: ["p"], rules, sites };
    } else {
      const parameters = d === "main" ? ["x"] : ["x", "y"];
      definitions[d] = { parameters, root: expression(4, parameters.map((p) => `${d}.${p}`), true), sites };
    }
  });
  const pool = { seven: 7, zero: 0, one: 1, three: 3, pair: ["tuple", ["three", "one"]] };
  const [W, C] = [pick([60, 300, 1000, 2000]), pick([20, 100, 1000, 1000])];
  return document(definitions, { W, C, pool: Object.fromEntries(Object.entries(pool)) });
}
/** Numbers from 0 to 1, the same ones for the same seed. */
function numbers(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), a | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 2 ** 32;
  };
}

// ----------------------------------------------------------- against the tool

function compare(evaluator) {
  const folder = mkdtempSync(join(tmpdir(), "alive-"));
  const start = join(folder, "start.json");
  const record = join(folder, "record.jsonl");
  const kept = flag("--keep");
  let written = 0;
  /** "same", or what is different; null if the evaluator refuses the start. */
  function one(text) {
    const { batch, start: name } = JSON.parse(text);
    const input = Buffer.from(text);
    const wrote = spawnSync(evaluator, [`${batch}/${name}`, "ordinary", "program-stdin", `${input.length}`], { input, maxBuffer: 2 ** 30 });
    if (wrote.status !== 0) return null;
    writeFileSync(start, text);
    writeFileSync(record, wrote.stdout);
    const here = count(text);
    if (!here) return /"kind":"pre-entry"/.test(wrote.stdout) ? { said: "same", facts: new Set(["refused before the run"]), peaks: [0, 0], steps: 0 } : { said: "only the page refuses it", facts: new Set() };
    const { counted, run } = here;
    const told = {};
    const facts = new Set([run.outcome.kind === "stop" ? `stop: ${run.outcome.axis}` : run.outcome.kind]);
    if (counted.full) facts.add("longer than the page counts");
    if (counted.stays.peak !== counted.goes.peak) facts.add("another peak if the caller goes");
    for (const [option, way] of [["keep", counted.stays], ["go", counted.goes]]) {
      const tool = spawnSync("python3", ["-B", join(repository, "docs/start/alive.py"), start, record, "--last-call", option, "--table"], { encoding: "utf8", maxBuffer: 2 ** 30 });
      if (tool.status !== 0) return { said: `the tool: ${tool.stderr.trim()}`, facts };
      const lines = tool.stdout.split("\n");
      const table = lines.slice(1).filter((line) => /^ *\d+  .* \d+ +\d+ +\d+ +\d+ +\d+(  |$)/.test(line)).map((line) => line.replace(/  (<- peak|refused or stopped).*$/, "").trim().split(/ +/).slice(-5).map(Number));
      const mine = way.rows.asked.map((asked, i) => [way.rows.values[i], way.rows.calls[i], way.rows.names[i], asked, way.sum(i)]);
      if (!counted.full && table.length !== mine.length) return { said: `${option}: ${table.length} steps, here ${mine.length}`, facts };
      const other = mine.findIndex((row, i) => row.join() !== table[i].join());
      if (other >= 0) return { said: `${option}: step ${other + 1} is ${table[other]}, here ${mine[other]}`, facts };
      const [, peak, at] = tool.stdout.match(/^Peak: (\d+), at step (\d+) /m) ?? [0, 0, 0];
      told[option] = [Number(peak), Number(at), run.events.length];
      if (!counted.full && (Number(peak) !== way.peak || Number(at) !== way.peakAt)) return { said: `${option}: the peak is ${peak} at ${at}, here ${way.peak} at ${way.peakAt}`, facts };
    }
    if (kept) writeFileSync(join(kept, `${++written}.json`), JSON.stringify({ text, told }));
    return { said: "same", facts, peaks: [counted.stays.peak, counted.goes.peak], steps: run.events.length };
  }
  function part(name, texts) {
    const counts = { runs: 0, differ: 0, steps: 0 };
    const facts = {};
    for (const [label, text] of texts) {
      const got = one(text);
      if (!got) continue;
      counts.runs++;
      for (const fact of got.facts) facts[fact] = (facts[fact] ?? 0) + 1;
      if (got.said !== "same") {
        counts.differ++;
        wrong++;
        console.log(`DIFFERS ${label}: ${got.said}`);
      } else {
        counts.steps += got.steps;
        if (name !== "drawn programs") console.log(`agrees  ${label}: ${got.steps} steps, peak ${got.peaks[0]}, or ${got.peaks[1]} if the caller goes`);
      }
      if (counts.runs === Number(flag("--draw", 200)) && name === "drawn programs") break;
    }
    console.log(`${name}: ${counts.runs} runs, ${counts.steps} steps, ${counts.differ} differ (${Object.entries(facts).map(([k, v]) => `${k} ${v}`).join(", ")})\n`);
  }
  const only = flag("--only", "shelf examples drawn").split(" ");
  const shelf = join(folder, "shelf");
  if (only.includes("shelf")) {
    const made = spawnSync("python3", ["-B", join(repository, "examples/run.py"), "all", "--evaluator", evaluator, "--prepare", "--records", shelf], { encoding: "utf8" });
    if (made.status !== 0) throw new Error(`examples/run.py: ${made.stderr}`);
    part("the shelf", readdirSync(shelf).filter((f) => f.endsWith("start.json")).sort().map((f) => [f, readFileSync(join(shelf, f), "utf8")]));
  }
  if (only.includes("examples")) part("the page's examples", examples.map((e) => [e.title, e.document]));
  const random = numbers(Number(flag("--seed", 1)));
  if (only.includes("drawn")) part("drawn programs", (function* () { for (let i = 1; ; i++) yield [`drawn ${i}`, draw(random)]; })());
  rmSync(folder, { recursive: true });
}
if (flag("--reference")) compare(flag("--reference"));

console.log(wrong ? `${wrong} wrong` : "all as it should be");
process.exit(wrong ? 1 : 0);
