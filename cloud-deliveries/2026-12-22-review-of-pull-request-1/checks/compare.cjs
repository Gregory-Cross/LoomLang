/* The reviewer's comparison of an evaluator module (loom.js) with the reference evaluator.
 *   node compare.cjs LOOM_JS EVALUATOR STARTS.jsonl [--quiet]
 * Per start and observer it compares: refusal kind, report (whole object) or number of faults, public
 * outcome, both sums paid, and for every step the site, visit, activation, requested pair, debit, both
 * allowances left, THE VALUE of the step, whether that value was held before, the possible sizes when
 * work is refused, and the free steps in order (rule chosen, let bound to which value, branch chosen).
 * Values are compared by one content table for both sides. If a start has `expect`, both sides are
 * also held against it. Exit 1 on any difference. */
"use strict";
const { readFileSync } = require("node:fs");
const { spawn } = require("node:child_process");
const [loomPath, evaluator, file, ...flags] = process.argv.slice(2);
const parse = (t) => JSON.parse(t, (_, v, c) => (typeof v === "number" ? BigInt(c.source) : v));
const canon = (v) => Array.isArray(v) ? v.map(canon) : v && typeof v === "object" ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, canon(v[k])])) : v;
const text = (v) => JSON.stringify(canon(v), (_, x) => (typeof x === "bigint" ? `#${x}` : x === undefined ? "undefined" : x));
const table = new Map();
const id = (key) => { if (!table.has(key)) table.set(key, table.size); return table.get(key); };
const num = (n) => id(`n${n}`), tup = (c) => id(`t${c.join()}`), cas = (choice, count, k, c) => id(`c${count}.${k}.${c}.${choice}`);

function reference(key, bytes, observer) {
  return new Promise((done, fail) => {
    const child = spawn(evaluator, [key, observer, "program-stdin", String(bytes.length)]);
    const o = [], e = [];
    child.stdout.on("data", (x) => o.push(x)); child.stderr.on("data", (x) => e.push(x));
    const clock = setTimeout(() => { late = true; child.kill("SIGKILL"); }, 10000); let late = false;
    child.stdin.on("error", () => {}); child.on("error", fail); child.stdin.end(bytes);
    child.on("close", (code) => {
      clearTimeout(clock); if (late) return done({ kind: "capped" });
      if (code === 2) { const m = Buffer.concat(e).toString().trim(); return done({ kind: "tool", faults: /has (\d+) pre-entry faults/.exec(m)?.[1], message: m }); }
      if (code !== 0) return done({ kind: `reference exit ${code}`, message: Buffer.concat(e).toString().slice(0, 300) });
      done(readRecords(Buffer.concat(o).toString().trimEnd().split("\n").map(parse), parse(bytes.toString())));
    });
  });
}
function readRecords(records, start) {
  const last = records.at(-1);
  if (last.kind === "pre-entry") { const { report } = last; return { kind: "report", cause: report.cause, report: text(report) }; }
  const values = new Map(), name = (r) => JSON.stringify(r, (_, v) => (typeof v === "bigint" ? String(v) : v));
  const empty = tup([]), none = cas("option", 2n, 0n, empty);
  values.set(name(["builtin", "empty-tuple"]), empty); values.set(name(["builtin", "none"]), none); values.set(name(["canonical", "natural-zero"]), num(0n));
  const ofPool = (first) => { // own stack, since a pool chain can be long
    const todo = [first], known = (l) => values.get(name(l));
    while (todo.length) {
      const label = todo.at(-1), e = start.pool[label]; if (known(label) !== undefined) { todo.pop(); continue; }
      const kids = typeof e === "bigint" || e[0] === "natural" ? [] : e[0] === "tuple" ? e[1] : [e[4]], open = kids.filter((k) => known(k) === undefined);
      if (open.length) { for (const k of new Set(open)) todo.push(k); continue; }
      values.set(name(label), typeof e === "bigint" ? num(e) : e[0] === "natural" ? num(BigInt("0b" + [...e[2]].reverse().join(""))) : e[0] === "tuple" ? tup(kids.map(known)) : cas(e[1], e[2], e[3], known(e[4]))); todo.pop();
    }
    return known(first);
  };
  const value = (r) => (typeof r === "string" ? ofPool(r) : values.get(name(r)) ?? `unknown ${name(r)}`);
  const events = [], free = [];
  for (const r of records) {
    if (r.kind === "private-event") {
      const pub = r.fragments.map((f) => f.publication).find(Boolean);
      let v = null;
      if (pub && !pub.bindings) {
        if (pub.natural !== undefined) values.set(name(pub.reference), num(pub.natural));
        else if (pub.route === "tuple" && pub.arity !== undefined) values.set(name(pub.reference), num(pub.arity));
        else if (pub.header?.kind === "tuple" && pub.slots) values.set(name(pub.reference), tup(pub.slots.map(value)));
        else if (pub.header?.kind === "case" && pub.slots) values.set(name(pub.reference), cas(pub.header.choice, pub.header.count, pub.header.alternative, value(pub.slots[0])));
        v = value(pub.reference);
      }
      let possible = r.fragments.map((f) => f.width_evidence?.possible_widths).find(Boolean) ?? null;
      if (possible) { const m = possible.members ?? [possible.lower, possible.upper]; possible = [m[0], m.at(-1)]; }
      events.push({ site: r.site, visit: r.visit, activation: r.activation, requested: r.requested, debit: r.event_debit, left: r.settled, value: v, held: pub?.interned === true, possible });
    } else if (r.transition === "let-extension") free.push([events.length, "let", r.site, value(r.reference ?? r.binding?.reference)]);
    else if (r.transition === "analysis-select") free.push([events.length, "select", r.site, r.selection.kind === "branch" ? Number(r.selection.position) : r.selection.kind === "Q-CaseNone" ? "none" : "else", value(r.subject_reference)]);
    else if (r.transition === "rule-selection" && r.selection === "matched") free.push([events.length, "rule", r.target, Number(r.selected.rule)]);
  }
  const { later_readable_state, public_actions, ...outcome } = last.projection;
  const paid = events.reduce((s, e) => [s[0] + e.debit[0], s[1] + e.debit[1]], [0n, 0n]);
  return { kind: "run", outcome, paid, events, free };
}
function subject(Loom, bytes, observer) {
  let start, admitted;
  try { start = Loom.readStart(Loom.decode(bytes)); admitted = Loom.admit(start, observer); }
  catch (e) { if (e instanceof Loom.DocumentError) return { kind: "tool", faults: e.grounds && String(e.grounds.count), message: e.message.slice(0, 200) }; return { kind: `CRASH ${e.constructor.name}: ${e.message.slice(0, 120)}` }; }
  if (admitted.refused) {
    const { category, cause, locus, extras } = admitted.refused;
    return { kind: "report", cause, report: text({ category, cause, detail: cause, phase: "pre-entry", subject: { kind: "program", program: start.context.get("program") }, locus, ...extras }) };
  }
  const { run } = admitted;
  try { while (run.next()); } catch (e) { return { kind: `CRASH in the run ${e.constructor.name}: ${e.message.slice(0, 120)}` }; }
  const ids = new Map();
  const value = (root) => { // own stack, since a value can be deep
    const todo = [root];
    while (todo.length) {
      const v = todo.at(-1); if (ids.has(v)) { todo.pop(); continue; }
      const kids = v.kind === "tuple" ? v.fields : v.kind === "case" ? [v.payload] : [];
      const open = kids.filter((k) => !ids.has(k));
      if (open.length) { todo.push(...open); continue; }
      ids.set(v, v.kind === "natural" ? num(v.value) : v.kind === "tuple" ? tup(kids.map((k) => ids.get(k))) : cas(v.choice, v.count, v.number, ids.get(v.payload))); todo.pop();
    }
    return ids.get(root);
  };
  // A shared value can be exponentially long in print. Such a start is counted as CAPPED, never as agreement.
  const long = new Map();
  const length = (root) => { const todo = [root]; while (todo.length) { const v = todo.at(-1), kids = v.kind === "tuple" ? v.fields : v.kind === "case" ? [v.payload] : [], open = kids.filter((k) => !long.has(k));
    if (open.length) { todo.push(...open); continue; } long.set(v, kids.reduce((s, k) => s + long.get(k), v.kind === "natural" ? Number(v.width) : 12)); todo.pop(); } return long.get(root); };
  if ([run.outcome.value, ...(run.outcome.arguments ?? [])].some((v) => v && length(v) > 3e6)) return { kind: "capped" };
  const free = [];
  const events = run.events.map((e, i) => {
    for (const t of e.then) free.push([i + 1, t.kind, t.kind === "rule" ? t.target.name : t.kind === "let" ? t.binder.written : t.site.name,
      ...(t.kind === "let" ? [value(t.value)] : t.kind === "rule" ? [t.rule] : [t.outside ? "none" : t.arm ? t.site.arms.indexOf(t.arm) : "else", value(t.value)])]);
    const refused = e.status === "refused" && run.outcome.axis === "work" && e.possible;
    return { site: e.site.name, visit: e.visit, activation: e.activation, requested: e.price, debit: e.debit, left: e.after, value: e.value && value(e.value), held: e.reused, possible: refused ? [e.possible.low, e.possible.high] : null };
  });
  const shown = (v) => (v.kind === "natural" ? v.value : Loom.show(v)), end = run.outcome, outcome = {};
  if (end.kind === "result") outcome.result = shown(end.value);
  else if (end.kind === "failure") outcome.failure = { held: [], payload: { definition: end.definition, arguments: end.arguments.map(shown) } };
  else outcome.stop = end.axis ? { axis: end.axis } : { cause: end.cause };
  if (observer === "linked-exact") Object.assign(outcome, { selected_debit: run.sample.debit, available: run.sample.available });
  return { kind: "run", outcome, paid: [start.grant.get("W") - run.work, start.grant.get("C") - run.construction], events, free };
}
function difference(a, b) {
  if (a.kind !== b.kind) return `playground ${a.kind} ${a.cause ?? a.message ?? text(a.outcome)} | reference ${b.kind} ${b.cause ?? b.message ?? text(b.outcome)}`;
  if (a.kind === "tool") return a.faults === b.faults ? null : `faults ${a.faults} (${a.message}) | ${b.faults} (${b.message})`;
  if (a.kind === "report") return a.report === b.report ? null : `${a.report} | ${b.report}`;
  const n = Math.max(a.events.length, b.events.length);
  for (let i = 0; i < n; i++) if (text(a.events[i]) !== text(b.events[i])) return `step ${i + 1}: ${text(a.events[i])} | ${text(b.events[i])}`;
  for (let i = 0; i < Math.max(a.free.length, b.free.length); i++) if (text(a.free[i]) !== text(b.free[i])) return `free step ${i + 1}: ${text(a.free[i])} | ${text(b.free[i])}`;
  for (const k of ["outcome", "paid"]) if (text(a[k]) !== text(b[k])) return `${k}: ${text(a[k])} | ${text(b[k])}`;
  return null;
}
/** Does a side give the answer that was worked out by hand? */
function unexpected(side, [kind, detail, paid, steps, only], observer) {
  if (only === "ordinary only" && observer !== "ordinary") return side.kind === "report" || side.kind === "tool" || detail === undefined ? null : `expected a refusal under linked-exact, got ${text(side.outcome)}`;
  if (kind === "tool" || kind === "report") return side.kind === kind && (!detail || side.cause === detail) ? null : `expected ${kind} ${detail ?? ""}, got ${side.kind} ${side.cause ?? side.message ?? text(side.outcome)}`;
  if (side.kind !== "run") return `expected ${kind} ${detail}, got ${side.kind} ${side.cause ?? side.message ?? ""}`;
  const { result, stop, failure } = side.outcome;
  const got = failure ? ["failure", `${failure.payload.definition}(${failure.payload.arguments.join(",")})`] : stop ? (stop.axis ? ["stop", stop.axis] : ["interrupted", stop.cause]) : ["result", String(result)];
  const want = [kind, String(detail)];
  if (text(got) !== text(want)) return `expected ${want}, got ${got}`;
  if (paid && String(side.paid) !== String(paid)) return `expected paid ${paid}, got ${side.paid}`;
  if (steps && side.events.length !== steps) return `expected ${steps} steps, got ${side.events.length}`;
  return null;
}
module.exports = { subject, difference };
if (require.main === module) (async () => {
  const Loom = require(require("node:path").resolve(loomPath));
  const starts = readFileSync(file, "utf8").trimEnd().split("\n").map((l) => JSON.parse(l));
  const count = { runs: 0, agree: 0, differ: 0, "against the hand answer": 0 }, kinds = {};
  let steps = 0, next = 0;
  const work = async () => {
    while (next < starts.length) {
      const { name, text: doc, base64, expect } = starts[next++];
      const bytes = base64 ? Buffer.from(base64, "base64") : Buffer.from(doc);
      let key = "Review/S"; try { const d = JSON.parse(bytes); key = `${d.batch}/${d.start}`; } catch {}
      for (const observer of ["ordinary", "linked-exact"]) {
        const a = subject(Loom, bytes, observer); if (a.kind === "capped") { count.capped = (count.capped ?? 0) + 1; continue; }
        const b = await reference(key, bytes, observer); if (b.kind === "capped") { count.capped = (count.capped ?? 0) + 1; continue; }
        const d = difference(a, b), side = b.kind === "run" ? (b.outcome.failure ? "failure" : b.outcome.stop ? (b.outcome.stop.axis ? `stop: ${b.outcome.stop.axis}` : "interrupted") : "result") : b.kind;
        kinds[side] = (kinds[side] ?? 0) + 1; steps += b.events?.length ?? 0; count.runs++; count[d ? "differ" : "agree"]++;
        if (flags.includes("--messages") && a.kind === "tool" && observer === "ordinary") console.log(`TOOL ${name}\n   ${a.message}\n   ${b.message}`);
        if (d) console.log(`DIFFER ${name} (${observer})\n   ${d.slice(0, 700)}`);
        if (expect) for (const [who, s] of [["playground", a], ["reference", b]]) { const u = unexpected(s, expect, observer); if (u) { count["against the hand answer"]++; console.log(`HAND ${name} (${observer}) ${who}: ${u.slice(0, 300)}`); } }
      }
    }
  };
  await Promise.all([1, 2, 3, 4].map(work));
  console.log(`${starts.length} starts, ${steps} steps of the reference. ${JSON.stringify(count)}\nby kind on the reference: ${JSON.stringify(kinds)}`);
  process.exit(count.differ || count["against the hand answer"] ? 1 : 0);
})();
