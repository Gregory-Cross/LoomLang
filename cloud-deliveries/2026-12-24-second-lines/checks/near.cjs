// node near.cjs LOOM.js EVALUATOR [SEED] [COUNT] [STEPS]   Drawn starts near a limit of the page, an allowance, or a wrong kind: page against reference.
// The reference has none of the page's limits. So LOOM.js is read with small ones (64 digits an answer, 38 steps, 2,500 digits kept), and where the
// page has to give up is worked out here from the reference's record alone. Shares no code with the delivery or its reading.
"use strict";
const fs = require("node:fs"), os = require("node:os"), path = require("node:path"), { spawnSync } = require("node:child_process");
const [loom, evaluator, seed = "145", count = "500"] = process.argv.slice(2);
const BITS = 64n, STEPS = Number(process.argv[6] ?? 38), KEPT = 2500n;
let text = fs.readFileSync(loom, "utf8");
for (const [a, b] of [["E4_BITS = 1000000n", `E4_BITS = ${BITS}n`], ["E4_KEPT = 8000000000n", `E4_KEPT = ${KEPT}n`], ["E4_EVENTS = 1000000;", `E4_EVENTS = ${STEPS};`]]) {
  if (text.split(a).length !== 2) throw new Error("not there once: " + a);
  text = text.replace(a, b);
}
const small = path.join(fs.mkdtempSync(path.join(os.tmpdir(), "near-")), "loom.js"); fs.writeFileSync(small, text);
const Loom = require(small);
let s = BigInt(seed) * 0x9e3779b97f4a7c15n & 0xffffffffffffffffn;
const rnd = (n) => { s ^= s << 13n & 0xffffffffffffffffn; s ^= s >> 7n; s ^= s << 17n & 0xffffffffffffffffn; return Number((s >> 11n) % BigInt(n)); };
const pick = (a) => a[rnd(a.length || 1)], width = (n) => BigInt(n.toString(2).length);
const long = (w) => { let v = 1n; for (let i = 1; i < w; i++) v = 2n * v + BigInt(rnd(2)); return v; };
const NEW = ["mul", "divmod", "shl", "shr", "and", "or", "xor"], OLD = ["add", "sub", "compare"];
const bytes = (d) => Buffer.from(JSON.stringify(d, (_, v) => (typeof v === "bigint" ? JSON.rawJSON(String(v)) : v)));

function draw(kind) {
  const pool = {}, seen = new Map(), sites = {}; let n = 0;
  const lab = (raw) => { const k = JSON.stringify(raw, (_, v) => typeof v === "bigint" ? "n" + v : v); if (!seen.has(k)) { seen.set(k, "p" + seen.size); pool["p" + (seen.size - 1)] = raw; } return seen.get(k); };
  const at = (form) => { sites["e" + n] = form; return "e" + n++; };
  const lit = (v) => at(["literal", lab(v)]);
  const num = () => pick([() => 0n, () => 1n, () => BigInt(rnd(9)), () => long(1 + rnd(20)), () => long(28 + rnd(8)), () => long(60 + rnd(9)), () => 1n << BigInt(rnd(70)), () => (1n << BigInt(1 + rnd(66))) - 1n])();
  const odd = () => pick([() => lit(["tuple", []]), () => at(["tuple", [lit(num())]]), () => at(["case", "option", rnd(2), lit(num())]), () => at(["prim", "compare", [lit(num()), lit(num())]])])();
  const value = (scope, deep) => {
    if (kind === "wrong kind" && rnd(4) === 0) return odd();
    if (deep > 2 || rnd(3) === 0) return rnd(2) ? lit(num()) : at(["local", pick(scope)]);
    const op = rnd(5) ? pick(NEW) : pick(OLD);
    const right = (op === "shl" || op === "shr") && rnd(6) ? lit(pick([0n, 1n, 2n, BigInt(rnd(70)), 63n, 64n, 65n, long(1 + rnd(12))])) : value(scope, deep + 1);
    return at(["prim", op, [value(scope, deep + 1), right]]);
  };
  let definitions, answer;
  const loops = kind === "limit" ? rnd(2) : rnd(5) === 0;
  if (loops) { // f(i, s): i turns in last place, s built up by one operation
    const op = pick(NEW), k = pick([1n, 2n, 3n, 7n, long(3 + rnd(20))]), turns = BigInt(rnd(8));
    lab(0n); lab(1n);
    definitions = { d: { parameters: ["x"], root: "r", sites: { r: ["call", "f", ["i", "v"]], i: ["literal", lab(turns)], v: ["local", "d.x"] } },
      f: { parameters: ["i", "s"], root: "a", sites: { a: ["case_of", "c", "order", [[2, "g"]], "z"], c: ["prim", "compare", ["i1", "o"]], i1: ["local", "f.i"], o: ["literal", lab(0n)], z: ["local", "f.s"],
        g: ["call", "f", ["m", "t"]], m: ["prim", "sub", ["i2", "one"]], i2: ["local", "f.i"], one: ["literal", lab(1n)], t: ["prim", op, ["s1", "k"]], s1: ["local", "f.s"], k: ["literal", lab(k)] } } };
    answer = ["f", "t"];
  } else {
    const l = "l"; sites[l] = null;
    const a = value(["d.x"], 0), scope = ["d.x", "d.l"];
    const b = value(scope, 1), root = at(["tuple", [at(["local", "d.l"]), b]]);
    sites[l] = ["let", a, root];
    definitions = { d: { parameters: ["x"], root: l, sites } };
    answer = ["d", root];
  }
  return { batch: "near", start: "s", context: { admission: "A", admission_map: "M", build: "B", descriptors: { canonical: "K0", hash: "H0", profile: "a4-pair" }, export: "b", program: "P", schedule: "no-external-interruption", scope: "serial-root" },
    pool, admissions: { h: lab(num()) }, offered: ["h"], builtin_pool: [], grant: { W: 1n << 40n, C: 1n << 30n }, declarations: [], program: { entry: "d", definitions }, selection: [...answer, 1] };
}
const read = (t) => JSON.parse(t, (_, v, c) => (typeof v === "number" ? BigInt(c.source) : v));
function reference(d) {
  const b = bytes(d), p = spawnSync(evaluator, ["near/s", "ordinary", "program-stdin", String(b.length)], { input: b, maxBuffer: 1 << 28, timeout: 4000 });
  if (p.status !== 0) return { refused: p.status, err: String(p.stderr) };
  const r = String(p.stdout).trimEnd().split("\n").map(read), end = r.at(-1);
  if (end.kind !== "public-projection") return { refused: "report" };
  const { result, stop, failure } = end.projection;
  return { events: r.filter((e) => e.kind === "private-event"), end: result !== undefined ? "result " + result : stop ? "stop " + (stop.axis ?? stop.cause) : "failure" };
}
const str = (v) => Array.isArray(v) ? "[" + v.map(str) + "]" : String(v);
const refStep = (e) => { const p = e.fragments.find((f) => f.phase === "Commit")?.publication; return [e.site, e.visit, e.activation, str(e.requested), str(e.event_debit), str(e.balances_before), str(e.settled), p?.reference === undefined ? "-" : str(p.reference)].join(" "); };
const text1 = (v) => v.kind === "natural" ? String(v.value) : Loom.show(v);
function page(d) {
  const { run, refused } = Loom.admit(Loom.readStart(bytes(d).toString()), "ordinary");
  if (refused) return { refused: "report" };
  while (run.next()); const o = run.outcome;
  return { run, end: o.kind === "result" ? "result " + text1(o.value) : o.kind === "stop" ? "stop " + (o.axis ?? o.cause) : o.kind,
    steps: run.events.map((e) => [e.site.name, e.visit, e.activation, e.price ? str(e.price.map((x) => x ?? "null")) : "null", str(e.debit), str(e.before), str(e.after), e.value ? str(run.name(e.value)) : "-"].join(" ")) };
}
/** From the reference's record: after how many paid steps must the page give up, and at a step it can't pay or before one? null: never. */
function due(d, ref) {
  const both = width(d.grant.W) + width(d.grant.C); let kept = 0n;
  for (const [i, e] of ref.events.entries()) {
    if (i >= STEPS) return { at: i, inside: false };
    const stopped = str(e.event_debit) === "[0,0]"; // refused, or stopped before its commit: comes before every limit
    if (stopped) return null;
    if (NEW.includes(e.event) && e.event_debit[1] > BITS) return { at: i, inside: true, why: "answer" };
    kept += e.event_debit[1] + both;
    if (kept > KEPT) return { at: i, inside: true, why: "kept" };
  }
  return null;
}
const tally = {}, wrong = []; const add = (k) => { tally[k] = (tally[k] ?? 0) + 1; };
for (let i = 0, done = 0; done < Number(count); i++) {
  const kind = ["limit", "allowance", "wrong kind"][i % 3], d = draw(kind);
  const whole = reference(d); if (!whole.events) { add("left out, the reference: " + ({ null: "more than 4 seconds", 4: "a limit of its own", 2: "refuses the document" }[whole.refused] ?? "a report")); if (![null, 4, 2, "report"].includes(whole.refused)) wrong.push(whole); continue; }
  const e = pick(whole.events.filter((x) => NEW.includes(x.event)).concat(rnd(4) ? [] : whole.events)) ?? whole.events.at(-1);
  if (kind !== "limit" || rnd(3) === 0) {
    const used = [d.grant.W - e.balances_before[0], d.grant.C - e.balances_before[1]], by = pick([0n, 0n, 1n, 2n]);
    if (e.requested?.[0] != null) {
      const c = e.event === "shl" && rnd(2) ? 2 : rnd(3), w = used[0] + e.requested[0] - by;
      if (c === 0) d.grant.W = w < 0n ? 0n : w;
      else if (c === 1 && e.event_debit[1] > 0n) d.grant.C = used[1] + e.event_debit[1] - (by > 1n ? 1n : by);
      else if (e.event === "shl") { // the border of the certified stop: what is left has b - 2 or b - 1 digits, b being the width of the amount
        const q = e.fragments.find((f) => f.phase === "Quote").e4_price; let b = 2n;
        while (b < 40n && q.alpha - b + (1n << b) - 1n !== q.R) b++;
        d.grant.W = used[0] + (1n << (b - 2n)) - BigInt(rnd(2));
      }
      else d.context.schedule = { selection: [...e.site.split("."), e.visit], after: pick(["before-quote", "hold", "commit"]), cause: "drawn" };
    }
  }
  const ref = reference(d), mine = page(d); done++;
  if (!ref.events) { wrong.push(["reference refuses", ref.err]); continue; }
  const cut = due(d, ref), n = cut ? cut.at : ref.events.length, want = ref.events.slice(0, n).map(refStep), got = mine.steps.slice(0, n);
  const end = cut ? "incomplete" : ref.end, length = cut ? cut.at + (cut.inside ? 1 : 0) : ref.events.length;
  const wk = ref.events.some((x) => x.primitive?.route?.includes("wrong-kind") && NEW.includes(x.event));
  add(`${kind}: ${end.startsWith("result") ? "result" : end}${cut ? " (" + (cut.why ?? "steps") + ")" : ""}`); if (wk) add("with a wrong kind at a new operation");
  if (ref.events.some((x) => x.fragments.some((f) => f.work_certificate))) add("with a certified stop");
  if (ref.events.length === STEPS) add("exactly as many steps as the limit");
  const j = want.findIndex((x, k) => x !== got[k]);
  if (j >= 0 || mine.end !== end || mine.steps.length !== length) wrong.push([kind, `step ${j + 1}`, want[j], got[j], end.slice(0, 80), mine.end.slice(0, 80), length, mine.steps.length]);
}
for (const k of Object.keys(tally).sort()) console.log(`${tally[k]}  ${k}`);
for (const w of wrong.slice(0, 5)) console.log("DIFFERENT", w);
console.log(`seed ${seed}: ${count} starts, ${wrong.length} different`);
process.exit(wrong.length ? 1 : 0);
