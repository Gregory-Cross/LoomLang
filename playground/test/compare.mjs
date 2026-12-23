/*
 * Compares playground/loom.js with the reference evaluator, and prints one line
 * per start. results.txt is this script's output.
 *
 *     python3 build_reference.py --ocamlopt PATH --out NEW_FOLDER
 *     node compare.mjs --reference NEW_FOLDER/evaluator > results.txt
 *
 * Both observers run on every start. Two runs agree when every event has the
 * same site, visit, activation, requested price, paid price and remaining
 * allowances, both on work and on construction, the same answer to "was this
 * value already there", and when the public outcome is the same: the result in full, or the reason for the stop, and for
 * linked-exact also the selected event's price and what was left after it.
 *
 * Exit code 0: no part has a difference except the five starts of part 5 that
 * carry an explanation.
 */
import { spawnSync } from "node:child_process";
import { readFileSync, readdirSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import { edgeCases, ruleCases } from "./edge-cases.mjs";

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
const text = (value) => JSON.stringify(byName(value), (_, v) => (typeof v === "bigint" ? `#${v}` : v)).replace(/"#(\d+)"/g, "$1");

// ------------------------------------------------- the two sides, one shape

function reference(bytes, observer, key) {
  const run = spawnSync(evaluator, [key, observer, "program-stdin", String(bytes.length)], { input: bytes, maxBuffer: 2 ** 30 });
  // A document that is too long is refused unread, which closes the pipe early.
  if (run.error && run.error.code !== "EPIPE") throw run.error;
  if (run.status === 2) {
    const message = run.stderr.toString().trim();
    return { kind: "tool error", message, faults: BigInt(/has (\d+) pre-entry faults/.exec(message)?.[1] ?? 0) };
  }
  if (run.status !== 0) throw new Error(`the reference ended with exit code ${run.status} on ${key}`);
  const records = run.stdout.toString().trimEnd().split("\n").map(parse);
  const last = records.at(-1);
  if (last.kind === "pre-entry") return { kind: "report", report: last.report };
  if (last.kind !== "public-projection") throw new Error(`no projection for ${key}`);
  const events = records.filter((r) => r.kind === "private-event");
  const { later_readable_state, public_actions, ...outcome } = last.projection;
  return {
    kind: "run",
    paid: events.at(-1).committed_pair,
    outcome,
    events: events.map((e) => ({
      site: e.site, visit: e.visit, activation: e.activation, requested: e.requested, paid: e.event_debit, left: e.settled,
      reused: e.fragments.some((f) => f.publication?.interned === true),
    })),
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
      site: e.site.name, visit: e.visit, activation: e.activation, requested: e.price, paid: e.debit, left: e.after, reused: e.reused,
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
  if (side.kind === "report") return `report ${side.report.cause ?? side.report.detail}`;
  const { result, stop, failure } = side.outcome;
  let end = failure ? `failure of ${failure.payload.definition}` : `result ${result}`;
  if (stop) end = stop.axis ? `stop: ${stop.axis}` : `interrupted: ${stop.cause}`;
  if (end.length > 60) end = `${end.slice(0, 57)}...`;
  return `${end}, paid (${side.paid}), ${side.events.length} events`;
}

// ------------------------------------------------------------------ the parts

const totals = [];
/**
 * `against` gives the other side of a start: the reference, or a prediction.
 * `explained` maps a start to [reason, settle]. settle(ours, theirs) removes
 * exactly the explained point from their side; anything left still counts.
 */
function part(title, starts, against, explained = {}) {
  console.log(`\n${title}\n${"-".repeat(title.length)}`);
  const count = { starts: 0, purchases: 0, agree: 0, known: 0, differ: 0 };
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
      const [reason, settle] = explained[name] ?? [];
      const left = reason ? difference(ours, settle(ours, theirs)) : found;
      count[left ? "differ" : "known"]++;
      notes.push(left ? `    DIFFERENT (${observer}) ${left}` : `    EXPLAINED: ${reason} (${observer}) ${found}`);
    }
    console.log(`${notes.some((n) => /DIFFERENT|EXPLAINED/.test(n)) ? "x" : "="} ${name}: ${brief(ours)}`);
    for (const note of new Set(notes)) console.log(note);
  }
  totals.push([title, count]);
}

const key = (bytes) => {
  const { batch, start } = JSON.parse(bytes);
  return `${batch}/${start}`;
};
const profile = (document) => document.context.descriptors.profile;
const onReference = ({ bytes, key: given }, observer) => reference(bytes, observer, given ?? key(bytes));

const folders = ["derived", "gaps", "mixed", "prices"];
const files = folders.flatMap((folder) => readdirSync(`${repository}${E3}${folder}`).sort().map((name) => `${folder}/${name}`));
const onProfile = (name) => files.filter((path) => profile(JSON.parse(file(E3 + path))) === name).map((path) => ({ name: path, bytes: file(E3 + path) }));
const byteCases = parse(file(`${E3}byte-cases.json`).toString());
const offers = [...byteCases.reports, ...byteCases.interruptions].map(({ offer, ...expected }) => ({
  name: `byte-cases.json ${offer.start}`,
  bytes: Buffer.from(`${JSON.stringify(offer, (_, v) => (typeof v === "bigint" ? JSON.rawJSON(v.toString()) : v))}\n`),
  profile: profile(offer),
  expected,
}));

console.log("Loom playground against the reference evaluator");
console.log('"=" both agree under both observers, "x" they differ. Prices are (work, construction).');

part("1. Every a3a-pair start in compiler/m2/editions/E3", [...onProfile("a3a-pair"), ...offers.filter((o) => o.profile === "a3a-pair")], onReference);

part(
  "2. The playground's own a3a-pair examples",
  examples.filter((e) => e.document.includes("a3a-pair")).map((e) => ({ name: e.id, bytes: Buffer.from(e.document) })),
  onReference,
);

part("3. Small a3a-pair starts for places where the rules are unclear", edgeCases, onReference);

// ---- a3b-pair: the reference does not have this profile. Two weaker checks.

const refused = onProfile("a3b-pair").filter(({ bytes }) => ["ordinary", "linked-exact"].every((o) => reference(bytes, o, key(bytes)).kind === "tool error"));
console.log(`\na3b-pair: the reference refuses ${refused.length} of ${onProfile("a3b-pair").length} files as tool errors. NOT RUN on the reference; parts 4 and 5 are weaker checks.`);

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
  "4. Every start in E3 against the edition's own desk predictions (not a run of the reference)",
  [
    ...onProfile("a3a-pair"),
    ...onProfile("a3b-pair"),
    ...offers.map((o) => ({ ...o, observers: o.expected.expected_line ? [o.expected.observer] : undefined })),
  ],
  predicted,
);

// Batches 4, 6 and 14 have case analysis and rules on the older profile b4-pair,
// whose prices for these forms are the same. Turn each start into an a3b-pair
// start the way E3-f does, and compare with the reference on the original.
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
const installed = [
  "edition 3 has the empty tuple from the start, so forming it finds a value that is already there. The price is the same.",
  (ours, theirs) => ({ ...theirs, events: theirs.events.map((e, i) => ({ ...e, reused: ours.events[i]?.reused })) }),
];
const write = (document) => Buffer.from(JSON.stringify(document, (_, v) => (typeof v === "bigint" ? JSON.rawJSON(v.toString()) : v)));
const older = ["b4", "b6", "b14"].flatMap((batch) => parse(file(`reference/ocaml/${batch}-program-starts.json`).toString()).map((start) => ({ batch, start })));
const carried = older.map(({ batch, start }) => ({ name: `${batch} ${start.start}`, bytes: write(asE3(start)), original: write(start) }));
part(
  "5. b4-pair starts carried to a3b-pair, against the reference on the b4-pair original",
  carried,
  ({ original }, observer, ours) => {
    const theirs = reference(original, observer, key(original));
    // The older reports are laid out differently (no `cause`): only the detail compares.
    if (theirs.kind !== "report" || theirs.report.cause || theirs.report.detail !== ours.report?.detail) return theirs;
    return ours;
  },
  {
    "b4 G28": [
      "b4-pair refuses a case directly inside a case, edition 3 allows it (CASE.md, Admission and evidence).",
      (ours, theirs) => (theirs.report?.detail === "absent-argument-contribution" && ours.outcome?.result === "ch0.0(ch0.1(2))" ? ours : theirs),
    ],
    "b6 G13": [
      "edition 3 renames this cause from incomplete-branch-coverage to incomplete-case-coverage (E3-d).",
      (ours, theirs) => (theirs.report?.detail === "incomplete-branch-coverage" && ours.report?.cause === "incomplete-case-coverage" ? ours : theirs),
    ],
    "b4 G13": installed, "b4 G24": installed, "b4 G25": installed,
  },
);

part("6. Small a3b-pair starts with outcomes worked out by hand from the rules", ruleCases, ({ expected }, observer, ours) => {
  if (!expected.refusal) return { ...expected, kind: "run", events: ours.events ?? [] };
  return { kind: "tool error", faults: ours.message?.includes(expected.refusal) ? undefined : -1n };
});

console.log("\nTotals\n------");
let bad = 0;
for (const [title, { starts, purchases, agree, known, differ }] of totals) {
  bad += differ;
  console.log(`${title}\n    ${starts} starts, ${purchases} runs: ${agree} agree, ${known} explained differences, ${differ} other differences`);
}
process.exit(bad ? 1 : 0);
