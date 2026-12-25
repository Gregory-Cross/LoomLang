/*
 * Compares playground/loom.js with the reference evaluator, and prints one line
 * per start. results.txt is this script's output.
 *
 *     python3 build_reference.py --ocamlopt PATH --out NEW_FOLDER
 *     node compare.mjs --reference NEW_FOLDER/evaluator > results.txt
 *
 * Against the reference, every start runs under both observers. Two runs agree
 * when every event has the same site, visit, activation, requested price, paid
 * price and remaining allowances, both on work and on construction, the same
 * names (of the operands, of the value given, both at Stage and at Commit, and
 * of the slots of a value formed) and the same free steps after it (a let, the
 * branch or the rule taken), and when the public outcome is the same:
 * the result in full, the failure with its arguments, or the reason for the
 * stop, and for linked-exact also the selected event's price and what was left
 * after it.
 *
 * Exit code 0: no part has a difference.
 */
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFileSync, readdirSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import { edgeCases, nameCases, ruleCases } from "./edge-cases.mjs";

const require = createRequire(import.meta.url);
const Loom = require("../loom.js");
const examples = require("../examples.js");

const flag = process.argv.indexOf("--reference");
if (flag < 0) {
  console.error("usage: node compare.mjs --reference PATH_TO_EVALUATOR");
  process.exit(2);
}
const evaluator = process.argv[flag + 1];
const repository = fileURLToPath(new URL("../../", import.meta.url));
const E3 = "compiler/m2/editions/E3/";
const file = (path) => readFileSync(repository + path);

// JSON.parse rounds large numbers; the source text of each numeral does not.
const parse = (text) => JSON.parse(text, (_, value, { source }) => (typeof value === "number" ? BigInt(source) : value));
const byName = (value) => {
  if (Array.isArray(value)) return value.map(byName);
  if (value === null || typeof value !== "object") return value;
  return Object.fromEntries(Object.keys(value).sort().map((name) => [name, byName(value[name])]));
};
function text(value) {
  if (typeof value === "bigint") return String(value);
  if (Array.isArray(value)) return "[" + value.map(v => text(v) ?? "null").join(",") + "]";
  if (value !== null && typeof value === "object")
    return "{" + Object.keys(value).sort().filter(k => text(value[k]) !== undefined)
      .map(k => JSON.stringify(k) + ":" + text(value[k])).join(",") + "}";
  return JSON.stringify(value);
}

// ------------------------------------------------- the two sides, one shape

/** The free steps after an event: a let that got its value, a branch, a rule. */
function freeStep({ transition, site, selection, selected }) {
  if (transition === "let-extension") return [`let ${site}`];
  if (transition === "analysis-select") {
    const taken = { branch: `branch ${selection.position}`, else: "otherwise", "Q-CaseNone": "nothing" }[selection.kind];
    if (!taken) throw new Error(`the reference has an unknown selection at ${site}: ${selection.kind}`);
    return [`${site} takes ${taken}`];
  }
  if (transition === "rule-selection" && selection === "matched") return [`rule ${selected.rule} of ${selected.body.definition}`];
  return [];
}
const freeNote = ({ kind, site, arm, outside, target, rule, binder }) => {
  if (kind === "let") return `let ${binder.written}`;
  if (kind === "rule") return `rule ${rule} of ${target.name}`;
  return `${site.name} takes ${arm ? `branch ${site.arms.indexOf(arm)}` : outside ? "nothing" : "otherwise"}`;
};

function reference({ bytes }, observer) {
  let key = "x/x"; // for a text that JSON.parse can't read
  try {
    const { batch, start } = JSON.parse(bytes);
    if (typeof batch === "string" && typeof start === "string") key = `${batch}/${start}`;
  } catch {}
  const run = spawnSync(evaluator, [key, observer, "program-stdin", String(bytes.length)], { input: bytes, maxBuffer: 2 ** 30 });
  // A document that is too long is refused unread, which closes the pipe early. Windows calls that EOF.
  if (run.error && !["EPIPE", "EOF"].includes(run.error.code)) throw run.error;
  if (run.status === 2) {
    const message = run.stderr.toString().trim();
    // An OCaml program that crashes also ends with 2. Only the size limit is meant to.
    if (message.startsWith("Fatal error") && !message.includes("a start of more than")) throw new Error(`the reference crashed on ${key}: ${message}`);
    return { kind: "tool error", message, faults: BigInt(/has (\d+) pre-entry faults/.exec(message)?.[1] ?? 0) };
  }
  if (run.status !== 0) throw new Error(`the reference ended with exit code ${run.status} on ${key}`);
  const records = run.stdout.toString().trimEnd().split("\n").map(parse);
  const last = records.at(-1);
  if (last.kind === "pre-entry") return { kind: "report", report: last.report };
  if (last.kind !== "public-projection") throw new Error(`no projection for ${key}`);
  const events = [];
  for (const record of records) {
    if (record.kind === "private-event") events.push({ ...record, free: [] });
    else if (record.kind === "private-structure") events.at(-1).free.push(...freeStep(record));
  }
  const { later_readable_state, public_actions, ...outcome } = last.projection;
  return {
    kind: "run",
    paid: events.at(-1).committed_pair,
    outcome,
    events: events.map((e) => ({
      site: e.site, visit: e.visit, activation: e.activation, requested: e.requested, paid: e.event_debit, left: e.settled,
      ...recordNames(e), free: e.free,
    })),
  };
}

/** The names in an event: k for value k, else as the record has them. */
function recordNames(event) {
  const phase = (name) => event.fragments.find((f) => f.phase === name);
  const [quote, stage, publication] = [phase("Quote"), phase("Stage"), phase("Commit")?.publication];
  const names = (p) => {
    if (p?.reference === undefined) return null; // the entry and a call give no value; a label may be empty
    const formed = "header" in p || "natural" in p || (event.event === "length" && p.route === "tuple");
    return { value: p.reference, formed: formed ? (p.slots ?? []) : null };
  };
  const { reference, operands } = event.source ?? {};
  return {
    // Before its quote a step is compared without the names of its operands.
    operandNames: quote ? (event.event === "entry" ? [reference] : (operands ?? quote.prepayment ?? []).map((x) => x.reference)) : null,
    stage: names(stage),
    commit: names(publication),
    // The earlier rule for names has this member. It must not pass by chance.
    interned: [stage, publication].some((p) => p && "interned" in p),
  };
}

function playground(bytes, observer) {
  let start;
  let admitted;
  try {
    start = Loom.readStart(Loom.decode(bytes));
    admitted = Loom.admit(start, observer);
  } catch (error) {
    if (error instanceof Loom.DocumentError) return { kind: "tool error", message: error.message, faults: error.grounds?.count ?? 0n };
    throw error;
  }
  if (admitted.refused) {
    const { category, cause, locus, extras } = admitted.refused;
    const subject = { kind: "program", program: start.context.get("program") };
    return { kind: "report", report: { category, cause, detail: cause, phase: "pre-entry", subject, locus, ...extras } };
  }
  const { run } = admitted;
  while (run.next());
  const { outcome: end, sample, events } = run;
  const named = ({ value, formation }) => value && {
    value: run.name(value),
    formed: formation && (value.kind === "tuple" ? value.fields : value.kind === "case" ? [value.payload] : []).map((v) => run.name(v)),
  };
  const shown = (value) => (value.kind === "natural" ? value.value : Loom.show(value));
  const outcome = {};
  if (end.kind === "result") outcome.result = shown(end.value);
  else if (end.kind === "failure") outcome.failure = { held: [], payload: { definition: end.definition, arguments: end.arguments.map(shown) } };
  else outcome.stop = end.axis ? { axis: end.axis } : { cause: end.cause };
  if (observer === "linked-exact") Object.assign(outcome, { selected_debit: sample.debit, available: sample.available });
  return {
    kind: "run",
    paid: [start.grant.get("W") - run.work, start.grant.get("C") - run.construction],
    outcome,
    events: events.map((e) => ({
      site: e.site.name, visit: e.visit, activation: e.activation, requested: e.price, paid: e.debit, left: e.after,
      operandNames: e.price && e.operands.map((v) => run.name(v)), stage: named(e), commit: named(e), interned: false, free: e.then.map(freeNote),
    })),
  };
}

/**
 * Where two sides first differ, or null. Tool errors have no agreed wording;
 * only the number of independent faults compares, where there are several.
 */
function difference(ours, theirs) {
  if (ours.kind !== theirs.kind) return `playground: ${brief(ours)} | reference: ${brief(theirs)}`;
  if (ours.kind === "tool error") return ours.faults === (theirs.faults ?? ours.faults) ? null : `${ours.faults} faults | ${theirs.faults} faults`;
  if (ours.kind === "report") return text(ours.report) === text(theirs.report) ? null : `${text(ours.report)} | ${text(theirs.report)}`;
  for (let i = 0; i < Math.max(ours.events.length, theirs.events.length); i++) {
    const [a, b] = [ours.events[i] ?? null, theirs.events[i] ?? null];
    if (text(a) !== text(b)) return `event ${i + 1}: ${text(a)} | ${text(b)}`;
  }
  for (const part of ["outcome", "paid"]) if (text(ours[part]) !== text(theirs[part])) return `${part}: ${text(ours[part])} | ${text(theirs[part])}`;
  return null;
}

function brief(side) {
  if (side.kind === "tool error") return `tool error (${side.message})`;
  if (side.kind === "report") return `report ${side.report.cause}`;
  const { result, stop, failure } = side.outcome;
  let end = failure ? `failure of ${failure.payload.definition}` : `result ${result}`;
  if (stop) end = stop.axis ? `stop: ${stop.axis}` : `interrupted: ${stop.cause}`;
  if (end.length > 60) end = `${end.slice(0, 57)}...`;
  return `${end}, paid (${side.paid}), ${side.events.length} events`;
}

// ------------------------------------------------------------------ the parts

const totals = [];
/** `against` gives the other side of a start: the reference, or a prediction. */
function part(title, starts, against) {
  console.log(`\n${title}\n${"-".repeat(title.length)}`);
  const count = { starts: 0, purchases: 0, agree: 0, differ: 0 };
  for (const { name, bytes, observers = ["ordinary", "linked-exact"], ...rest } of starts) {
    count.starts++;
    const notes = [];
    let ours;
    for (const observer of observers) {
      count.purchases++;
      ours = playground(bytes, observer);
      const theirs = against({ name, bytes, ...rest }, observer, ours);
      const found = difference(ours, theirs);
      if (ours.kind === "tool error" && theirs.message) notes.push(`    the reference: ${theirs.message}`);
      if (!found) {
        count.agree++;
        continue;
      }
      count.differ++;
      notes.push(`    DIFFERENT (${observer}) ${found}`);
    }
    console.log(`${notes.some((n) => n.includes("DIFFERENT")) ? "x" : "="} ${name}: ${brief(ours)}`);
    for (const note of new Set(notes)) console.log(note);
  }
  totals.push([title, count]);
}

const profile = (document) => document.context.descriptors.profile;

const folders = ["derived", "gaps", "mixed", "prices"];
const files = folders.flatMap((folder) => readdirSync(`${repository}${E3}${folder}`).sort().map((name) => `${folder}/${name}`));
const onProfile = (name) => files.filter((path) => profile(JSON.parse(file(E3 + path))) === name).map((path) => ({ name: path, bytes: file(E3 + path) }));
const write = (document) => Buffer.from(JSON.stringify(document, (_, v) => (typeof v === "bigint" ? JSON.rawJSON(v.toString()) : v)));
const suite = (batch) => parse(file(`reference/ocaml/${batch}-program-starts.json`).toString());
const byteCases = parse(file(`${E3}byte-cases.json`).toString());
const offers = [...byteCases.reports, ...byteCases.interruptions].map(({ offer, ...expected }) => ({
  name: `byte-cases.json ${offer.start}`,
  bytes: write(offer),
  profile: profile(offer),
  expected,
}));

console.log("Loom playground against the reference evaluator");
console.log('"=" both sides agree, "x" they differ. Prices are (work, construction).');

const inE3 = (name) => [...onProfile(name), ...offers.filter((o) => o.profile === name)];
part("1. Every a3a-pair start in compiler/m2/editions/E3", inE3("a3a-pair"), reference);
part(
  "2. Every a3b-pair start there, and the reference's own suite a3b",
  // One start of the suite is of edition 2, whose profiles the playground refuses.
  [...inE3("a3b-pair"), ...suite("a3b").filter((start) => profile(start) !== "a2-pair").map((start) => ({ name: `suite a3b ${start.start}`, bytes: write(start) }))],
  reference,
);
part("3. The playground's own examples", examples.map((e) => ({ name: e.id, bytes: Buffer.from(e.document) })), reference);
part("4. Small starts for places where the rules are unclear or little tested", [...edgeCases, ...ruleCases, ...nameCases], reference);

// These suites are for the older profile b4-pair: b6 has case analysis, b14 has
// rules. Turn each start into an a3b-pair start the way E3-f does.
function asE3(start) {
  const { admission_mode, rule_mode, ...rest } = start;
  const pool = { ...rest.pool };
  const label = (wanted, entry) => {
    const found = Object.keys(pool).find((name) => text(pool[name]) === text(entry));
    if (found) return found;
    pool[wanted] = entry;
    return wanted;
  };
  const empty = label("E3empty", ["tuple", []]);
  const none = label("E3none", ["case", "option", 2n, 0n, empty]);
  const context = { ...rest.context, descriptors: { ...rest.context.descriptors, profile: "a3b-pair" } };
  return { ...rest, context, pool, builtin_pool: [empty, none] };
}
part(
  "5. The starts of the reference's suites b4, b6 and b14, rewritten for a3b-pair",
  ["b4", "b6", "b14"].flatMap((batch) => suite(batch).map((start) => ({ name: `${batch} ${start.start}`, bytes: write(asE3(start)) }))),
  reference,
);

// ---- Not the reference: outcomes that people worked out from the rules.

const checks = parse(file(`${E3}checks.json`).toString());
const predictions = new Map(Object.values(checks.examples).map((p) => [p.file, p]));
for (const [name, p] of Object.entries(checks.derived_predictions)) predictions.set(`derived/${name}.json`, { ...p, outcome: p.status });

/** A predicted value: a number, a list of fields, or [choice, number, payload]. */
function written(value) {
  if (!Array.isArray(value)) return String(value);
  if (typeof value[0] === "string") return `${value[0]}.${value[1]}(${written(value[2])})`;
  return `⟨${value.map(written).join(",")}⟩`;
}

/**
 * Fills a desk prediction out to a full side. The edition predicts no list of
 * steps, so all but the last one are copied from ours. That last step, the
 * number of steps and the amount paid are predicted for some starts only.
 */
function predicted({ name, expected }, observer, ours) {
  if (expected?.expected_line) return { kind: "report", report: parse(expected.expected_line).report };
  if (expected) {
    const { later_readable_state, public_actions, ...outcome } = parse(expected.expected_projection_line).projection;
    if (observer === "ordinary") for (const member of ["selected_debit", "available"]) delete outcome[member];
    const { site, visit, after, committed_prefix, committed_pair } = expected.terminal_stop;
    const count = committed_prefix + (after === "commit" ? 0n : 1n);
    return { kind: "run", paid: committed_pair, outcome, events: steps(ours, count, { site, visit }) };
  }
  const p = predictions.get(name);
  if (p.outcome === "tool-error") return { kind: "tool error" };
  // The predicted report is one sentence of prose that names the cause.
  if (p.outcome === "pre-entry") return { kind: "report", report: p.evidence.includes(ours.report?.cause) ? ours.report : {} };
  const outcome = {};
  const axis = { W: "work", C: "construction" }[p.outcome] ?? p.outcome;
  if (p.outcome === "return") outcome.result = Array.isArray(p.result) ? written(p.result) : p.result;
  else if (p.outcome === "failure") outcome.failure = p.result ? { held: [], payload: { definition: p.result.definition, arguments: p.result.arguments } } : ours.outcome.failure;
  else outcome.stop = { axis };
  if (observer === "linked-exact") [outcome.selected_debit, outcome.available] = p.linked;
  if (!p.last) return { kind: "run", paid: p.paid, outcome, events: ours.events ?? [] };
  const [definition, occurrence, visit] = p.last.site;
  const last = { site: `${definition}.${occurrence}`, visit, requested: p.last.request };
  // What was left before the last step is the grant without the predicted prefix.
  const paid = ours.events?.at(-1).paid ?? [];
  last.left = p.grant.map((grant, i) => grant - p.last.prefix[i] - paid[i]);
  return { kind: "run", paid: p.paid, outcome, events: steps(ours, p.count, last) };
}

/** Our steps with the predicted number of them and the predicted last one. */
function steps(ours, count, last) {
  const events = (ours.events ?? []).slice(0, Number(count) - 1);
  return [...events, { ...ours.events?.at(-1), ...last }];
}
part(
  "6. Every start in E3 against the edition's own desk predictions (not a run of the reference)",
  [
    ...onProfile("a3a-pair"),
    ...onProfile("a3b-pair"),
    ...offers.map((o) => ({ ...o, observers: o.expected.expected_line ? [o.expected.observer] : undefined })),
  ],
  predicted,
);

part("7. The a3b-pair starts of part 4 against outcomes worked out by hand from the rules", ruleCases.map((c) => ({ ...c, observers: ["ordinary"] })), ({ expected }, observer, ours) => {
  if (expected.outcome) return { ...expected, kind: "run", events: ours.events ?? [] };
  if (expected.cause) return { kind: "report", report: ours.report?.cause === expected.cause ? ours.report : {} };
  return { kind: "tool error", faults: ours.message?.includes(expected.refusal) ? undefined : -1n };
});

part("8. The starts for names of part 4 against names worked out by hand", nameCases, ({ expected }, observer, ours) => {
  const events = (ours.events ?? []).slice(0, expected.length);
  return { ...ours, events: expected.map((names, i) => ({ ...events[i], stage: names, commit: names })) };
});

// ---- Edition 4: its own sealed set, one document on each line.

const E4 = file("compiler/m2/editions/E4/tests/starts.jsonl");
const lines = [];
for (let from = 0, end; (end = E4.indexOf(10, from)) >= 0; from = end + 1) lines.push(E4.subarray(from, end + 1));
const rows = file("compiler/m2/editions/E4/tests/SET.tsv").toString().trimEnd().split("\n").slice(1).map((row) => row.split("\t"));
const nameOf = new Map(rows.map((row) => [row.at(-1), row[0]]));
part(
  "9. Every start in compiler/m2/editions/E4/tests",
  lines.map((bytes) => ({ name: nameOf.get(createHash("sha256").update(bytes).digest("hex")), bytes })),
  reference,
);

console.log("\nTotals\n------");
let bad = 0;
for (const [title, { starts, purchases, agree, differ }] of totals) {
  bad += differ;
  console.log(`${title}\n    ${starts} starts, ${purchases} runs: ${agree} agree, ${differ} differ`);
}
process.exit(bad ? 1 : 0);
