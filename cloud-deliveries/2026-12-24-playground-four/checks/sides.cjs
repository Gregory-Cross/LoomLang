// Two sides of one run in one shape: the playground's own objects, and the record of the reference evaluator.
// Written for this reading; shares no code with playground/test/compare.mjs or with the delivery that is read.
"use strict";
const { spawn } = require("node:child_process");
const parse = (t) => JSON.parse(t, (_, v, { source }) => (typeof v === "number" ? BigInt(source) : v));
const text = (v) => typeof v === "bigint" ? v.toString() : v === undefined ? "undefined" : Array.isArray(v) ? `[${v.map(text).join()}]`
  : v && typeof v === "object" ? `{${Object.keys(v).sort().map((k) => `${k}:${text(v[k])}`).join()}}` : JSON.stringify(v);

/** A run that writes more than `most` bytes or needs more than `seconds` is ended and counts as too long. */
function launch(evaluator, bytes, observer, most = Infinity, seconds = 60) {
  let key = "x/x";
  try { const d = JSON.parse(bytes.toString("utf8")); if (typeof d.batch === "string" && typeof d.start === "string") key = `${d.batch}/${d.start}`; } catch {}
  return new Promise((done) => {
    const p = spawn(evaluator, [key, observer, "program-stdin", String(bytes.length)]);
    const out = [], err = [];
    let size = 0, long = false;
    const clock = setTimeout(() => { long = true; p.kill("SIGKILL"); }, seconds * 1000);
    p.stdout.on("data", (b) => { if ((size += b.length) > most) { long = true; p.kill(); } else out.push(b); }); p.stderr.on("data", (b) => err.push(b)); p.stdin.on("error", () => {});
    p.on("close", (code) => { clearTimeout(clock); done(long ? { code: "too long", out: "", err: "" } : { code, out: Buffer.concat(out).toString("utf8"), err: Buffer.concat(err).toString("utf8") }); });
    p.stdin.end(bytes);
  });
}

const num = (x) => (typeof x === "bigint" ? { n: x } : x); // power objects stay
/** What a page can show, read out of a record. */
function theirs({ code, out, err }) {
  if (code === 2 && !out && /^(program|refused|document|reader):/m.test(err)) return { kind: "document refused", faults: BigInt(/has (\d+) pre-entry faults/.exec(err)?.[1] ?? 0) };
  if (code !== 0) return { kind: `reference broke off (${code})`, err };
  const lines = out.trimEnd().split("\n").map(parse);
  const last = lines.at(-1);
  if (last.kind === "pre-entry") return { kind: "report", report: last.report };
  const steps = [];
  for (const r of lines) {
    if (r.kind === "private-structure") {
      const e = steps.at(-1);
      if (r.transition === "let-extension") e.free.push(["let", r.binder, r.reference]);
      else if (r.transition === "analysis-select") {
        const s = r.selection;
        if (s.kind === "branch") e.free.push(["branch", r.site, s.position, r.subject_reference, s.binding.binder, s.binding.reference]);
        else e.free.push([s.kind === "else" ? "otherwise" : "none", r.site, r.subject_reference]);
      } else if (r.transition === "rule-selection" && r.selection === "matched") e.free.push(["rule", r.target, r.selected.rule, (r.substitution ?? r.selected.substitution).map((b) => [b.binder, b.reference])]);
      continue;
    }
    if (r.kind !== "private-event") continue;
    const phase = (n) => r.fragments.find((f) => f.phase === n);
    const [quote, check, stage, size] = [phase("Quote"), phase("WorkCheck"), phase("Stage"), phase("SizePass")];
    const pub = phase("Commit")?.publication;
    const made = pub ?? stage;
    const e4 = quote?.e4_price, old = quote?.natural_add_price ?? quote?.natural_sub_price ?? quote?.b8_price;
    const s = check?.width_evidence?.possible_widths;
    let content;
    if (made?.natural_stages) content = { slots: made.slots, parts: made.natural_stages.map((x) => [x.natural, x.width, x.reference]) };
    else if (made?.natural !== undefined && "width" in made) content = { natural: made.natural, width: made.width };
    else if (made?.header?.kind === "case" ) content = { choice: [made.header.choice, made.header.count, made.header.alternative], slots: made.slots };
    else if (r.event === "length" && made?.arity !== undefined) content = { natural: made.arity, width: BigInt(made.arity.toString(2).length) };
    else if (made?.header) content = { slots: made.slots };
    steps.push({
      site: r.site, visit: r.visit, activation: r.activation, op: r.event, row: r.primitive?.route,
      asked: r.requested, paid: r.event_debit, before: r.balances_before, left: r.settled, total: r.committed_pair,
      parts: e4 && "R" in e4 && e4.R > 0n ? { sizes: e4.alpha, R: e4.R, T: e4.T, gamma: e4.gamma } : null,
      oldParts: old ? { R: old.R, T: old.T } : null,
      certified: !!check?.work_certificate,
      possible: s ? (s.kind === "set" ? { set: s.members } : { low: s.lower, high: s.upper }) : null,
      operands: quote ? (r.event === "entry" ? [r.source.reference] : (r.source?.operands ?? quote.prepayment ?? []).map((o) => o.reference)) : null,
      gives: made?.reference ?? null, content,
      waiting: [...r.pending_arguments.map((w) => ["call", w]), ...(r.pending_primitives ?? []).map((w) => ["prim", w]), ...(r.pending_construction ?? []).map((w) => ["form", w])]
        .map(([k, w]) => text([k, w.site, w.activation, w.completed.map((c) => c.reference)])).sort(),
      end: r.terminal?.stop ? (r.terminal.commit ? "stop after commit" : "stop") : "paid", free: [],
    });
  }
  const { later_readable_state, public_actions, ...outcome } = last.projection;
  return { kind: "run", steps, outcome };
}

/** The same out of the playground's objects. */
function ours(Loom, bytes, observer, bound = 5e6) {
  let start, admitted;
  try { start = Loom.readStart(Loom.decode(bytes)); admitted = Loom.admit(start, observer); }
  catch (e) { if (e instanceof Loom.DocumentError) return { kind: "document refused", faults: e.grounds?.count ?? 0n, message: e.message }; throw e; }
  if (admitted.refused) {
    const { category, cause, locus, extras } = admitted.refused;
    return { kind: "report", report: { category, cause, detail: cause, phase: "pre-entry", subject: { kind: "program", program: start.context.get("program") }, locus, ...extras } };
  }
  const { run } = admitted;
  while (run.events.length < bound && run.next());
  const o = run.outcome;
  if (!o) return { kind: "not ended" };
  if (o.kind === "incomplete") return { kind: "browser limit", why: o.cause, steps: run.events.length };
  const name = (v) => run.name(v), shown = (v) => (v.kind === "natural" ? v.value : Loom.show(v));
  const outcome = o.kind === "result" ? { result: shown(o.value) }
    : o.kind === "failure" ? { failure: { held: [], payload: { definition: o.definition, arguments: o.arguments.map(shown) } } }
    : { stop: o.axis ? { axis: o.axis } : { cause: o.cause } };
  if (observer === "linked-exact") Object.assign(outcome, { selected_debit: run.sample.debit, available: run.sample.available });
  const NEW = ["mul", "divmod", "shl", "shr", "and", "or", "xor"], OLD = ["add", "sub", "compare"];
  let total = [0n, 0n];
  const steps = run.events.map((e) => {
    const { site, value, operands } = e;
    total = [total[0] + e.debit[0], total[1] + e.debit[1]];
    const quoted = e.price ? (e.parts ?? Loom.quote(site.op, operands, e.before[0]).parts) : null;
    const numbers = operands.length === 2 && operands.every((v) => v.kind === "natural");
    const p = e.possible;
    let content;
    if (value && e.formation) {
      if (value.kind === "natural") content = { natural: BigInt(Loom.show(value)), width: value.width };
      else if (value.kind === "tuple") {
        content = { slots: value.fields.map(name) };
        if (site.op === "divmod" && operands[1].value > 0n) content.parts = value.fields.map((f) => [f.value, f.width, name(f)]);
      } else content = { choice: [value.choice, value.count, value.number], slots: [name(value.payload)] };
    }
    const waiting = [];
    for (let f = e.waiting; f; f = f.up) if (f.kind === "operands") {
      const op = f.site.op;
      waiting.push(text([op === "call" ? "call" : op === "tuple" || op === "case" ? "form" : "prim", f.site.name, f.activation, Loom.inOrder(f.obtained).map(name)]));
    }
    const stopped = e.status !== "paid";
    return {
      site: site.name, visit: e.visit, activation: e.activation, op: site.op,
      asked: e.price, paid: e.debit, before: e.before, left: e.after, total,
      parts: NEW.includes(site.op) && numbers && quoted?.length ? { sizes: quoted[0][1], R: quoted[1][1], T: quoted[2][1], gamma: quoted[3][1] } : null,
      oldParts: OLD.includes(site.op) && numbers && quoted?.length ? { R: quoted[1][1], T: quoted[2][1] } : null,
      certified: !!e.certified, possible: p ?? null,
      operands: e.price ? operands.map(name) : null, gives: value ? name(value) : null, content, waiting: waiting.sort(),
      end: stopped ? (e.debit[0] > 0n ? "stop after commit" : "stop") : "paid",
      free: e.then.map((t) => t.kind === "let" ? ["let", t.binder.written, name(t.value)]
        : t.kind === "rule" ? ["rule", t.target.name, BigInt(t.rule), null]
        : t.arm ? ["branch", t.site.name, BigInt(t.site.arms.indexOf(t.arm)), name(t.value), t.arm.binder.written, name(t.value.payload)]
        : [t.outside ? "none" : "otherwise", t.site.name, name(t.value)]),
    };
  });
  return { kind: "run", steps, outcome };
}

/** The possible constructions of a refusal for work: set for set, interval for interval, or the two powers of a certified stop. */
function samePossible(mine, record) {
  if (!mine) return false;
  if (record.set) return text(mine.members ?? (mine.high - mine.low <= 1n ? (mine.low === mine.high ? [mine.low] : [mine.low, mine.high]) : null)) === text(record.set);
  if (typeof record.low === "bigint") return !mine.symbolic && mine.low === record.low && mine.high === record.high;
  const digits = (o) => (1n << o.power) + o.plus - o.minus;
  const mean = (s) => { const m = /^2\^(\d+) \+ (\d+)(?: − (\d+))?$/.exec(s); return m && (1n << BigInt(m[1])) + BigInt(m[2]) - BigInt(m[3] ?? 0); };
  if (record.high.power > 100000n) return true; // too long to write out; counted by the caller
  return mean(mine.low) === digits(record.low) && mean(mine.high) === digits(record.high);
}

/** null, or [kind of difference, where, mine, the record's]. The first one of each kind. */
function differences(a, b) {
  const found = [];
  const note = (kind, where, x, y) => { if (!found.some((f) => f[0] === kind)) found.push([kind, where, text(x).slice(0, 300), text(y).slice(0, 300)]); };
  if (a.kind !== b.kind) return [["ending", "", a.kind + (a.why ?? a.message ?? ""), b.kind + (b.err ?? "")]];
  if (a.kind === "document refused") { if (b.faults !== a.faults) note("number of faults", "", a.faults, b.faults); return found; }
  if (a.kind === "report") { if (text(a.report) !== text(b.report)) note("report", "", a.report, b.report); return found; }
  if (a.steps.length !== b.steps.length) note("number of steps", "", a.steps.length, b.steps.length);
  for (let i = 0; i < Math.min(a.steps.length, b.steps.length); i++) {
    const [x, y] = [a.steps[i], b.steps[i]], where = `step ${i + 1} ${y.op} ${y.site}`;
    for (const k of ["site", "visit", "activation", "asked", "paid", "before", "left", "total", "parts", "oldParts", "certified", "operands", "gives", "content", "waiting", "end"]) {
      let [p, q] = [x[k], y[k]];
      if (k === "content" && q === undefined && p !== undefined && y.end === "paid") { note("content", where, p, q); continue; }
      if (k === "oldParts" && !(p && q)) continue;
      if (text(p) !== text(q)) note(k, where, p, q);
    }
    if (y.possible && !samePossible(x.possible, y.possible)) note("possible constructions", where, x.possible, y.possible);
    const free = (s) => s.free.map((f) => (f[0] === "rule" ? f.slice(0, 3) : f));
    if (text(free(x)) !== text(free(y))) note("free steps", where, free(x), free(y));
  }
  if (text(a.outcome) !== text(b.outcome)) note("outcome", "", a.outcome, b.outcome);
  return found;
}
module.exports = { launch, theirs, ours, differences, text, parse };
