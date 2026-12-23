/* The reviewer's own start documents for edition 3, with answers worked out from EDITION.md and
 * PROGRAM-INPUT.md before either evaluator was run on them. Prints one JSON line per start:
 * {name, text, expect}. `expect` is [kind, detail, [work, construction] paid, number of steps];
 * a missing part was not predicted. Usage: node starts.cjs > starts.jsonl */
"use strict";
const out = [];
const base = (profile) => ({
  batch: "Review", start: "S", context: { admission: "A0", admission_map: "M0", build: "B0",
    descriptors: { canonical: "K0", hash: "H0", profile }, export: "b", program: "P",
    schedule: "no-external-interruption", scope: "serial-root" },
  pool: { five: 5, two: 2, one: 1, seven: 7, pair: ["tuple", ["five", "two"]] },
  admissions: { h: "five" }, offered: ["h"], grant: { W: 1000, C: 1000 }, declarations: [["ch", 2]],
  program: { entry: "d", definitions: { d: { parameters: ["p"], root: "r", sites: { r: ["local", "d.p"] } } } },
  selection: ["d", "r", 1], builtin_pool: [],
});
/** main: sites of d with root r. change(document, definitions) edits the rest. */
function start(name, profile, main, expect, change = () => {}, spell = (t) => t) {
  for (const p of profile === "both" ? ["a3a-pair", "a3b-pair"] : [profile]) {
    const d = base(p);
    if (main) d.program.definitions.d.sites = main;
    change(d, d.program.definitions);
    const label = `${name} [${p}]`;
    d.start = label.replace(/["\\]/g, "'");
    out.push({ name: label, text: spell(JSON.stringify(d)), expect });
  }
}
const A = "a3a-pair", B = "a3b-pair", AB = "both";
const P = ["local", "d.p"], lit = (x) => ["literal", x];
const NONE = "option.0(⟨⟩)";
const tool = ["tool"], report = (cause) => ["report", cause];
const result = (v, w, c, n) => ["result", v, [w, c], n];

// ------------------------------------------------------------------ 1 document faults
const doc = (name, change, spell) => start(`doc: ${name}`, AB, null, tool, change, spell);
doc("empty text", undefined, () => "");
doc("trailing text", undefined, (t) => t + "x");
doc("number with a leading zero", undefined, (t) => t.replace('"W":1000', '"W":01000'));
doc("negative number", undefined, (t) => t.replace('"W":1000', '"W":-1'));
doc("fraction", undefined, (t) => t.replace('"W":1000', '"W":1.0'));
doc("true", undefined, (t) => t.replace('"W":1000', '"W":true'));
doc("escape in a string", undefined, (t) => t.replace('"B0"', '"B\\u0030"'));
doc("tab in a string", undefined, (t) => t.replace('"B0"', '"B\t0"'));
doc("member written twice", undefined, (t) => t.replace('"W":1000', '"W":1000,"W":1000'));
doc("trailing comma", undefined, (t) => t.replace('"offered":["h"]', '"offered":["h",]'));
doc("65 open arrays", undefined, (t) => t.replace('"B0"', "[".repeat(63) + "]".repeat(63)));
doc("byte order mark", undefined, (t) => "\ufeff" + t);
for (const [m, v] of [["admission_mode", "program-choice-roots"], ["rule_mode", "guard-free-first-match"], ["guard_mode", "x"], ["reading", "A"], ["statement", null], ["result_maps", {}], ["fixture_key", "k"], ["note", "x"]])
  doc(`top member ${m}`, (d) => { d[m] = v; });
for (const m of ["batch", "start", "context", "pool", "admissions", "offered", "grant", "declarations", "program", "selection", "builtin_pool"])
  start(`doc: without ${m}`, AB, null, tool, (d) => { d.__drop = m; }, (t) => { const d = JSON.parse(t); delete d[d.__drop]; delete d.__drop; return JSON.stringify(d); });
doc("unknown context member", (d) => { d.context.note = "x"; });
doc("unknown grant member", (d) => { d.grant.T = 1; });
doc("context label is a number", (d) => { d.context.build = 1; });
doc("export c", (d) => { d.context.export = "c"; });
doc("scope other", (d) => { d.context.scope = "parallel"; });
doc("two handles offered", (d) => { d.offered = ["h", "h"]; });
doc("no handle offered", (d) => { d.offered = []; });
doc("admission to an absent label", (d) => { d.admissions.g = "nothing"; });
doc("pool refers to an absent label", (d) => { d.pool.x = ["tuple", ["nothing"]]; });
doc("pool circle", (d) => { d.pool.x = ["tuple", ["y"]]; d.pool.y = ["tuple", ["x"]]; });
doc("equal content under two labels", (d) => { d.pool.x = 5; });
doc("equal content, digits and numeral", (d) => { d.pool.x = ["natural", 3, "101"]; });
doc("width wrong", (d) => { d.pool.x = ["natural", 3, "11"]; });
doc("highest digit zero", (d) => { d.pool.x = ["natural", 3, "010"]; });
doc("no digits", (d) => { d.pool.x = ["natural", 0, ""]; });
doc("builtin_pool names an absent label", (d) => { d.builtin_pool = ["nothing"]; });
doc("selection of two parts", (d) => { d.selection = ["d", "r"]; });
doc("selection visit is a string", (d) => { d.selection = ["d", "r", "1"]; });
for (const mark of ".(),⟨⟩") doc(`choice name with ${mark}`, (d) => { d.declarations.push([`a${mark}b`, 1]); });
doc("entry names nothing", (d) => { d.program.entry = "e"; });
doc("entry with two parameters", (d, q) => { q.d.parameters = ["p", "q"]; });
doc("entry with rules", (d, q) => { q.d = { parameters: ["p"], rules: [{ patterns: [["var", "x"]], body: "r" }], sites: { r: ["local", "d.r0.x"] } }; });
doc("root and rules", (d, q) => { q.d.rules = []; });
doc("neither root nor rules", (d, q) => { delete q.d.root; });
doc("definition with an extra member", (d, q) => { q.d.conditions = []; });
doc("site stands nowhere", (d, q) => { q.d.sites.loose = P; });
doc("one site in two tuple fields", (d, q) => { q.d.sites = { r: ["tuple", ["a", "a"]], a: P }; });
doc("one site in both positions of get", (d, q) => { q.d.sites = { r: ["get", "a", "a"], a: P }; });
doc("sites in a circle", (d, q) => { q.d.sites = { r: ["length", "r"] }; });
doc("local out of scope: let in its own initializer", (d, q) => { q.d.sites = { r: ["let", "a", "b"], a: ["local", "d.r"], b: P }; });
doc("local of another definition", (d, q) => { q.f = { parameters: ["q"], root: "a", sites: { a: P } }; });
doc("literal to an absent label", (d, q) => { q.d.sites = { r: lit("nothing") }; });
doc("call to an absent definition", (d, q) => { q.d.sites = { r: ["call", "f", ["a"]], a: P }; });
doc("call with one argument too few", (d, q) => { q.f = { parameters: ["a", "b"], root: "r", sites: { r: ["local", "f.a"] } }; q.d.sites = { r: ["call", "f", ["a"]], a: P }; });
doc("unknown form", (d, q) => { q.d.sites = { r: ["mul", "a", "a"], a: P }; });
doc("unknown primitive", (d, q) => { q.d.sites = { r: ["prim", "divmod", ["a", "a"]], a: P }; });
doc("a2 spelling of add", (d, q) => { q.d.sites = { r: ["add", "a", "b"], a: P, b: P }; });
doc("two parameters of one name", (d, q) => { q.f = { parameters: ["a", "a"], root: "r", sites: { r: lit("one") } }; });
doc("empty definition name", (d, q) => { q[""] = { parameters: ["a"], root: "r", sites: { r: lit("one") } }; });
doc("empty rule variable", (d, q) => { q.f = { parameters: ["a"], rules: [{ patterns: [["var", ""]], body: "r" }], sites: { r: lit("one") } }; });
doc("site with a dot", (d, q) => { q.d = { parameters: ["p"], root: "r.a", sites: { "r.a": P } }; });
doc("pattern with two children", (d, q) => { q.f = { parameters: ["a"], rules: [{ patterns: [["con", "ch", 0, [["var", "x"], ["var", "y"]]]], body: "r" }], sites: { r: lit("one") } }; });
doc("ruled body reads a parameter", (d, q) => { q.f = { parameters: ["a"], rules: [{ patterns: [["var", "x"]], body: "r" }], sites: { r: ["local", "f.a"] } }; });
doc("subject sees the branch binder", (d, q) => { q.d.sites = { r: ["case_of", "s", "ch", [[0, "b"]], "e"], s: ["local", "d.r.b0"], b: P, e: P }; });
doc("else sees the branch binder", (d, q) => { q.d.sites = { r: ["case_of", "s", "ch", [[0, "b"]], "e"], s: P, b: P, e: ["local", "d.r.b0"] }; });
doc("second branch sees the first binder", (d, q) => { q.d.sites = { r: ["case_of", "s", "ch", [[0, "b"], [1, "e"]], null], s: P, b: P, e: ["local", "d.r.b0"] }; });
doc("branch and rule variable of one written name", (d, q) => {
  q.f = { parameters: ["a"], rules: [{ patterns: [["var", "b0"]], body: "r0" }], sites: { r0: ["case_of", "s", "ch", [[0, "b"]], "e"], s: lit("one"), b: ["local", "f.r0.b0"], e: lit("one") } };
});
const sched = (sel, after, cause = "c") => (d) => { d.context.schedule = { selection: sel, after, cause }; };
doc("schedule at an unknown site", sched(["d", "x", 1], "commit"));
doc("schedule at visit zero", sched(["d", "r", 0], "commit"));
doc("schedule with an unknown phase", sched(["d", "r", 1], "after"));
doc("schedule at the entry of another definition", (d, q) => { q.f = { parameters: ["q"], root: "a", sites: { a: lit("one") } }; sched(["f", "entry", 1], "commit")(d); });
start("doc: schedule at a let", AB, { r: ["let", "a", "b"], a: P, b: P }, tool, sched(["d", "r", 1], "hold"));
doc("schedule with an extra member", (d) => { sched(["d", "r", 1], "hold")(d); d.context.schedule.x = 1; });
doc("schedule as another string", (d) => { d.context.schedule = "later"; });
doc("cause is a number", sched(["d", "r", 1], "hold", 5));

// accepted, though unusual
start("ok: names of host objects", AB, { r: ["let", "constructor", "toString"], constructor: ["local", "d.__p"], toString: ["local", "d.r"] },
  result(5, 3, 0, 3), (d, q) => { q.d.parameters = ["__p"]; d.pool.hasOwnProperty = 77; d.selection = ["d", "entry", 1]; d.declarations.push(["toString", 1], ["__proto__", 1], ["constructor", 1]); });
start("ok: empty names outside the program", AB, null, result(5, 2, 0, 2), (d) => { d.batch = ""; d.pool[""] = 9; d.admissions = { "": "five" }; d.offered = [""]; d.declarations.push(["", 1]); });
start("ok: 64 open arrays are too many only one deeper", AB, null, tool, undefined, (t) => t.replace('"B0"', "[".repeat(62) + "]".repeat(62))); // shape fault, still a tool error
start("ok: declarations as an object", AB, { r: ["case", "ch", 1, "a"], a: P }, result("ch.1(5)", 7, 2, 3), (d) => { d.declarations = { ch: 2 }; });
start("ok: member order reversed", AB, null, result(5, 2, 0, 2), undefined, (t) => JSON.stringify(Object.fromEntries(Object.entries(JSON.parse(t)).reverse())));
start("ok: numeral-like names keep their order", AB, { r: ["tuple", ["2", "1"]], 2: lit("two"), 1: lit("one") }, result("⟨2,1⟩", 9, 3, 4));

// ------------------------------------------------------------------ 2 one ground, several grounds
const f = (def) => (d, q) => { q.f = { parameters: ["q"], sites: {}, ...def }; };
const both = (...changes) => (d, q) => changes.forEach((c) => c(d, q));
const noW = (d) => { delete d.grant.W; }, noC = (d) => { delete d.grant.C; };
const unoffered = (d) => { d.offered = ["g"]; };
const redeclared = (d) => { d.declarations.push(["order", 3]); };
const twice = (d) => { d.declarations.push(["ch", 2]); };
start("report: W absent", AB, null, report("missing-required-grant"), noW);
start("report: W and C absent count once", AB, null, report("missing-required-grant"), both(noW, noC));
start("report: grant zero is present", AB, null, ["stop", "work", [0, 0], 1], (d) => { d.grant = { W: 0, C: 0 }; });
start("report: handle not admitted", AB, null, report("unadmitted-handle"), unoffered);
start("report: built-in redeclared", AB, null, report("built-in-choice-redeclared"), redeclared);
start("report: declared twice", AB, null, report("duplicate-choice-declaration"), twice);
start("report: input case of an undeclared choice", AB, null, report("choice-descriptor-outside-program"), (d) => { d.pool.x = ["case", "no", 2, 0, "five"]; d.admissions.h = "x"; });
start("report: input case with another count", AB, null, report("choice-descriptor-outside-program"), (d) => { d.pool.x = ["case", "ch", 3, 0, "five"]; d.admissions.h = "x"; });
start("report: input case number too big", AB, null, report("root-case-number-out-of-range"), (d) => { d.pool.x = ["case", "ch", 2, 2, "five"]; d.admissions.h = "x"; });
start("report: input case with both faults", AB, null, tool, (d) => { d.pool.x = ["case", "ch", 3, 3, "five"]; d.admissions.h = "x"; });
start("report: one faulty value on two paths is two", AB, null, tool, (d) => { d.pool.x = ["case", "ch", 2, 7, "five"]; d.pool.y = ["tuple", ["x", "x"]]; d.admissions.h = "y"; });
start("report: literal in a definition nobody calls", AB, null, report("root-case-number-out-of-range"), (d, q) => { d.pool.x = ["case", "ch", 2, 7, "five"]; d.pool.y = ["tuple", ["x"]]; f({ root: "a", sites: { a: lit("y") } })(d, q); });
start("report: builtin_pool", AB, null, report("root-case-number-out-of-range"), (d) => { d.pool.x = ["case", "ch", 2, 7, "five"]; d.pool.y = ["tuple", ["x"]]; d.builtin_pool = ["y"]; });
start("report: faulty pool entry reached by nothing", AB, null, result(5, 2, 0, 2), (d) => { d.pool.x = ["case", "no", 2, 7, "five"]; });
start("report: written case undeclared", AB, null, report("undeclared-choice"), f({ root: "a", sites: { a: ["case", "no", 0, "b"], b: lit("one") } }));
start("report: written case out of range", AB, null, report("case-number-out-of-range"), f({ root: "a", sites: { a: ["case", "ch", 2, "b"], b: lit("one") } }));
start("report: written case of a choice of count zero", AB, null, report("case-number-out-of-range"), both((d) => { d.declarations.push(["never", 0]); }, f({ root: "a", sites: { a: ["case", "never", 0, "b"], b: lit("one") } })));
start("report: selection faults are for linked-exact only", AB, null, ["result", 5, [2, 0], 2, "ordinary only"], (d) => { d.selection = ["d", "x", 1]; });
start("report: selection visit zero", AB, null, ["result", 5, [2, 0], 2, "ordinary only"], (d) => { d.selection = ["d", "r", 0]; });
start("report: selection visit zero at an unknown site", AB, null, ["result", 5, [2, 0], 2, "ordinary only"], (d) => { d.selection = ["d", "x", 0]; });
start("report: selection of a let", AB, { r: ["let", "a", "b"], a: P, b: P }, ["result", 5, [3, 0], 3, "ordinary only"]);
start("report: selection of the entry of another definition", AB, null, ["result", 5, [2, 0], 2, "ordinary only"], both(f({ root: "a", sites: { a: lit("one") } }), (d) => { d.selection = ["f", "entry", 1]; }));
start("report: selection of the top entry", AB, null, result(5, 2, 0, 2), (d) => { d.selection = ["d", "entry", 1]; });
start("report: huge selected visit", AB, null, result(5, 2, 0, 2), (d) => { d.selection = ["d", "r", "@"]; }, (t) => t.replace('"@"', "9".repeat(40)));
const branches = (arms, last, choice = "ch") => ({ r: ["case_of", "s", choice, arms.map((n, i) => [n, `b${i}`]), last ? "e" : null], s: P, ...Object.fromEntries(arms.map((_, i) => [`b${i}`, lit("one")])), ...(last && { e: lit("two") }) });
const sel = (d) => { d.selection = ["d", "s", 1]; };
start("report: analysis of an undeclared choice", B, branches([0], true, "no"), report("undeclared-analysis-choice"), sel);
start("report: branch twice", B, branches([0, 0], true), report("duplicate-branch-number"), sel);
start("report: branch out of range", B, branches([0, 2], true), report("branch-number-out-of-range"), sel);
start("report: branch out of range and twice is three", B, branches([2, 2], true), tool, sel);
start("report: a number not covered", B, branches([1], false), report("incomplete-case-coverage"), sel);
start("report: out of range does not cover", B, branches([0, 2], false), tool, sel);
start("report: analysis on a3a", A, branches([0, 1], false), report("missing-operation-row"), sel);
start("report: two analyses on a3a", A, { r: ["tuple", ["x", "y"]], x: ["case_of", "s", "ch", [], "a"], s: P, a: P, y: ["case_of", "t", "ch", [], "b"], t: P, b: P }, tool);
const ruled = (rules, parameters = ["q"]) => f({ parameters, rules, sites: Object.fromEntries(rules.map((r, i) => [r.body, lit("one")])) });
start("report: no rules", B, null, report("empty-rule-definition"), ruled([]));
start("report: no rules on a3a is two", A, null, tool, ruled([]));
start("report: rules on a3a", A, null, report("missing-operation-row"), ruled([{ patterns: [["var", "x"]], body: "a" }]));
start("report: head too long", B, null, report("rule-head-arity"), ruled([{ patterns: [["var", "x"], ["var", "y"]], body: "a" }]));
start("report: variable twice in a head", B, null, report("duplicate-pattern-variable"), ruled([{ patterns: [["var", "x"], ["con", "ch", 0, [["var", "x"]]]], body: "a" }], ["q", "s"]));
start("report: variable three times is two", B, null, tool, ruled([{ patterns: [["var", "x"], ["var", "x"], ["var", "x"]], body: "a" }], ["q", "s", "t"]));
start("report: same variable in two heads", B, null, result(5, 2, 0, 2), ruled([{ patterns: [["var", "x"]], body: "a" }, { patterns: [["var", "x"]], body: "b" }]));
start("report: pattern of an undeclared choice", B, null, report("undeclared-pattern-choice"), ruled([{ patterns: [["con", "no", 0, []]], body: "a" }]));
start("report: pattern out of range inside", B, null, report("pattern-alternative-out-of-range"), ruled([{ patterns: [["con", "ch", 0, [["con", "ch", 2, []]]]], body: "a" }]));
start("report: undeclared name used where it is declared twice", B, branches([0], true), report("duplicate-choice-declaration"), both(sel, twice));
start("report: declared twice, branch twice", B, branches([0, 0], true), tool, both(sel, twice));
start("report: grant and handle", AB, null, tool, both(noW, unoffered));
start("report: schedule and a missing grant: report comes first", AB, null, report("missing-required-grant"), both(noW, sched(["d", "entry", 1], "before-quote")));

// ------------------------------------------------------------------ 3 operands that are analyses (B14)
const an = (n, of = "d.p") => ({ [n]: ["case_of", `${n}s`, "ch", [[0, `${n}b`]], `${n}e`], [`${n}s`]: ["local", of], [`${n}b`]: lit("one"), [`${n}e`]: lit("two") });
const s1 = (d) => { d.selection = ["d", "entry", 1]; };
for (const op of ["add", "sub", "compare"]) {
  start(`operand: ${op}, first`, B, { r: ["prim", op, ["a", "b"]], ...an("a"), b: P }, tool, s1);
  start(`operand: ${op}, second`, B, { r: ["prim", op, ["b", "a"]], ...an("a"), b: P }, tool, s1);
  start(`operand: ${op}, shared`, B, { r: ["prim", op, ["a", "a"]], ...an("a") }, tool, s1);
}
start("operand: get, first", B, { r: ["get", "a", "b"], ...an("a"), b: P }, tool, s1);
start("operand: get, second", B, { r: ["get", "b", "a"], ...an("a"), b: P }, tool, s1);
start("operand: length", B, { r: ["length", "a"], ...an("a") }, tool, s1);
start("operand: through two lets, no work at all", B, { r: ["length", "l"], l: ["let", "i", "m"], i: P, m: ["let", "j", "a"], j: P, ...an("a") }, tool, both(s1, (d) => { d.grant = { W: 0, C: 0 }; }));
start("operand: analysis as initializer is fine", B, { r: ["let", "a", "x"], ...an("a"), x: ["length", "y"], y: ["local", "d.r"] }, result(NONE, 5, 0, 4), s1); // 5 is no case: none; entry, subject, read, length 1+1
start("operand: a call that returns an analysis is fine", B, { r: ["length", "c"], c: ["call", "f", ["x"]], x: P }, result(NONE, 6, 0, 5), both(s1, f({ root: "a", sites: an("a", "f.q") }))); // entry, x, call, f.as, length 2
start("operand: as a subject, field, payload, argument", B, { r: ["tuple", ["a", "k", "c"]], ...an("a"), k: ["case", "ch", 0, "b"], ...an("b"), c: ["call", "f", ["g"]], ...an("g") },
  ["result", `⟨${NONE},ch.0(${NONE}),${NONE}⟩`, [16, 6], 8], both(s1, f({ root: "a", sites: { a: ["local", "f.q"] } }))); // entry1, as1, bs1, case 1+2, gs1, call1, read1, tuple 3+3+1
start("operand: unreached definition", B, null, result(5, 2, 0, 2), f({ root: "l", sites: { l: ["length", "a"], ...an("a", "f.q") } }));
start("operand: in a branch that is not taken", B, { r: ["case_of", "s", "ch", [[0, "l"]], "e"], s: P, l: ["length", "a"], ...an("a"), e: P }, tool, s1);
const twoRules = (first) => (d, q) => { q.d.sites = { r: ["call", "f", ["x"]], x: P }; q.f = { parameters: ["q"], rules: [{ patterns: [first], body: "k" }, { patterns: [["var", "z"]], body: "l" }], sites: { k: lit("one"), l: ["length", "a"], ...an("a", "f.r1.z") } }; };
start("operand: rule after a head of variables", B, null, result(1, 4, 0, 4), both(s1, twoRules(["var", "y"])));
start("operand: rule after a head with a constructor", B, null, tool, both(s1, twoRules(["con", "ch", 0, []])));

// ------------------------------------------------------------------ 4 prices, exact grants and one short
const priced = (name, sites, paid, value, steps, change = () => {}) => {
  for (const [w, c, tag] of [[0, 0, "exact"], [1, 0, "work one short"], [0, 1, "construction one short"], [1, 1, "both one short"]]) {
    if (c && !paid[1]) continue;
    const last = paid[2]; // price of the last step
    const expect = tag === "exact" ? result(value, paid[0], paid[1], steps) : ["stop", w ? "work" : "construction", [paid[0] - last[0], paid[1] - last[1]], steps];
    start(`price: ${name}, ${tag}`, AB, sites, expect, (d, q) => { change(d, q); d.grant = { W: paid[0] - w, C: paid[1] - c }; });
  }
};
const two = (op, x, y) => ({ r: op === "get" ? ["get", "a", "b"] : ["prim", op, ["a", "b"]], a: lit(x), b: lit(y) });
priced("add 5 2", two("add", "five", "two"), [36, 3, [33, 3]], 7, 4);
priced("add 5 5 carries out", two("add", "five", "five"), [41, 4, [38, 4]], 10, 4);
priced("sub 5 2", two("sub", "five", "two"), [35, 2, [32, 2]], 3, 4);
priced("sub 1 5 is zero", two("sub", "one", "five"), [32, 1, [29, 1]], 0, 4);
priced("sub 5 5 is zero", two("sub", "five", "five"), [40, 1, [37, 1]], 0, 4);
priced("compare 5 2", two("compare", "five", "two"), [28, 2, [25, 2]], "order.2(⟨⟩)", 4);
priced("compare 5 7", two("compare", "five", "seven"), [39, 2, [36, 2]], "order.0(⟨⟩)", 4);
priced("compare 5 5", two("compare", "five", "five"), [39, 2, [36, 2]], "order.1(⟨⟩)", 4);
priced("add number and tuple", two("add", "five", "pair"), [8, 0, [5, 0]], NONE, 4);
priced("sub tuple and number", two("sub", "pair", "two"), [7, 0, [4, 0]], NONE, 4);
priced("compare tuple and tuple", two("compare", "pair", "pair"), [6, 0, [3, 0]], NONE, 4);
priced("get field 1", two("get", "pair", "one"), [6, 0, [3, 0]], 2, 4);
priced("get field 2 of 2", two("get", "pair", "two"), [7, 0, [4, 0]], NONE, 4);
priced("get from a number", two("get", "five", "one"), [8, 0, [5, 0]], NONE, 4);
priced("get at a tuple", two("get", "pair", "pair"), [6, 0, [3, 0]], NONE, 4);
priced("length of a pair", { r: ["length", "a"], a: lit("pair") }, [5, 2, [3, 2]], 2, 3);
priced("length of a number", { r: ["length", "a"], a: P }, [6, 0, [4, 0]], NONE, 3);
priced("tuple with a repeated value", { r: ["tuple", ["a", "b"]], a: P, b: P }, [12, 3, [9, 3]], "⟨5,5⟩", 4);
priced("empty tuple", { r: ["tuple", []] }, [2, 1, [1, 1]], "⟨⟩", 2);
priced("case with a number", { r: ["case", "ch", 1, "a"], a: P }, [7, 2, [5, 2]], "ch.1(5)", 3);
priced("case with a tuple", { r: ["case", "truth", 1, "a"], a: lit("pair") }, [5, 2, [3, 2]], "truth.1(⟨5,2⟩)", 3);
start("price: widths decide the size, no work", AB, two("add", "five", "seven"), ["stop", "work", [3, 0], 4], (d) => { d.grant = { W: 4, C: 0 }; });
start("price: repeated operand evaluated twice", AB, { r: ["prim", "add", ["a", "a"]], a: P }, result(10, 41, 4, 4), (d) => { d.selection = ["d", "a", 2]; });
start("price: zero input", AB, { r: ["prim", "sub", ["a", "b"]], a: P, b: P }, result(0, 26, 1, 4), (d) => { d.pool.z = 0; d.admissions.h = "z"; });

// ------------------------------------------------------------------ 5 scheduled stops at every kind of step
const kinds = {
  add: [two("add", "five", "two"), [3, 0], [36, 3], 4], get: [two("get", "pair", "one"), [3, 0], [6, 0], 4], tuple: [{ r: ["tuple", ["a"]], a: P }, [2, 0], [7, 2], 3],
  case: [{ r: ["case", "ch", 0, "a"], a: P }, [2, 0], [7, 2], 3], length: [{ r: ["length", "a"], a: lit("pair") }, [2, 0], [5, 2], 3],
  compare: [two("compare", "five", "two"), [3, 0], [28, 2], 4], local: [{ r: P }, [1, 0], [2, 0], 2], literal: [{ r: lit("two") }, [1, 0], [2, 0], 2],
  call: [{ r: ["call", "f", ["a"]], a: P }, [2, 0], [3, 0], 3],
};
const id = f({ root: "a", sites: { a: ["local", "f.q"] } });
for (const [kind, [sites, before, after, n]] of Object.entries(kinds)) {
  for (const hook of ["before-quote", "hold", "commit"])
    start(`stop: ${kind} ${hook}`, AB, sites, ["interrupted", "pressed", hook === "commit" ? after : before, n], both(kind === "call" ? id : () => {}, sched(["d", "r", 1], hook, "pressed")));
  start(`stop: ${kind} hold where the work is short`, AB, sites, ["stop", "work", before, n], both(kind === "call" ? id : () => {}, sched(["d", "r", 1], "hold"), (d) => { d.grant = { W: after[0] - 1, C: 99 }; }));
  start(`stop: ${kind} before-quote with nothing left`, AB, sites, ["interrupted", "c", before, n], both(kind === "call" ? id : () => {}, sched(["d", "r", 1], "before-quote"), (d) => { d.grant = { W: before[0], C: 0 }; }));
}
for (const hook of ["before-quote", "hold", "commit"]) start(`stop: entry ${hook}`, AB, null, ["interrupted", "c", [hook === "commit" ? 1 : 0, 0], 1], sched(["d", "entry", 1], hook));
start("stop: visit never reached", AB, null, result(5, 2, 0, 2), sched(["d", "r", 2], "commit"));
start("stop: cause is empty", AB, null, ["interrupted", "", [2, 0], 2], sched(["d", "r", 1], "commit", ""));
start("stop: construction short, hold", AB, two("add", "five", "two"), ["stop", "construction", [3, 0], 4], both(sched(["d", "r", 1], "hold"), (d) => { d.grant.C = 2; }));
start("stop: ruled call at commit does not try a rule", B, { r: ["call", "f", ["a"]], a: P }, ["interrupted", "c", [3, 0], 3], both(f({ rules: [{ patterns: [["con", "ch", 0, []]], body: "k" }], sites: { k: lit("one") } }), sched(["d", "r", 1], "commit")));
start("stop: inside a subject inside a subject", B, { r: ["case_of", "s", "ch", [], "e"], s: ["case_of", "t", "ch", [], "u"], t: P, u: P, e: P }, ["interrupted", "c", [1, 0], 2], both(s1, sched(["d", "t", 1], "hold")));

// ------------------------------------------------------------------ 6 analysis, rules, failures
const kase = (n, payload) => ({ s: ["case", "ch", n, "sp"], sp: payload });
start("analysis: branch binds the content", B, { r: ["case_of", "s", "ch", [[1, "x"], [0, "y"]], null], ...kase(0, P), x: lit("one"), y: ["local", "d.r.b1"] }, result(5, 8, 2, 4), sel);
start("analysis: else on a number not named", B, { r: ["case_of", "s", "ch", [[1, "x"]], "y"], ...kase(0, P), x: lit("one"), y: lit("two") }, result(2, 8, 2, 4), sel);
start("analysis: another choice gives none, not else", B, { r: ["case_of", "s", "truth", [[1, "x"]], "y"], ...kase(1, P), x: lit("one"), y: lit("two") }, result(NONE, 7, 2, 3), sel);
start("analysis: a tuple gives none", B, { r: ["case_of", "s", "ch", [], "y"], s: lit("pair"), y: lit("two") }, result(NONE, 2, 0, 2), sel);
start("analysis: count zero without branches", B, { r: ["case_of", "s", "never", [], null], s: P }, result(NONE, 2, 0, 2), both(sel, (d) => { d.declarations.push(["never", 0]); }));
start("analysis: none is looked into", B, { r: ["case_of", "s", "option", [[0, "x"]], "y"], s: ["get", "g", "i"], g: lit("pair"), i: lit("two"), x: ["local", "d.r.b0"], y: lit("two") }, result("⟨⟩", 8, 0, 5), sel);
start("analysis: work runs out in the subject", B, { r: ["case_of", "s", "ch", [], "y"], ...kase(0, P), y: lit("two") }, ["stop", "work", [2, 0], 3], both(s1, (d) => { d.grant.W = 6; }));
const open = (rules, sites, arg, more = {}) => (d, q) => { q.d.sites = { r: ["call", "f", ["x"]], x: arg, ...more }; q.f = { parameters: ["q"], rules, sites }; };
const pat = (n, ...c) => ["con", "ch", n, c];
const V = (x) => ["var", x];
start("rules: second fits", B, null, result(5, 9, 2, 5), open([{ patterns: [pat(0, V("x"))], body: "a" }, { patterns: [pat(1, V("x"))], body: "b" }], { a: lit("one"), b: ["local", "f.r1.x"] }, ["case", "ch", 1, "w"], { w: P }));
start("rules: nested pattern", B, null, result(5, 12, 4, 6), open([{ patterns: [pat(0, pat(1, V("x")))], body: "a" }], { a: ["local", "f.r0.x"] }, ["case", "ch", 0, "w"], { w: ["case", "ch", 1, "u"], u: P })); // 1+1+5+3+1+1
start("rules: same number of another choice", B, null, ["failure", "f(truth.1(5))", [8, 2], 4], open([{ patterns: [pat(1, V("x"))], body: "a" }], { a: lit("one") }, ["case", "truth", 1, "w"], { w: P }));
start("rules: bare pattern, content is another tuple", B, null, ["failure", "f(ch.0(⟨5,2⟩))", [6, 2], 4], open([{ patterns: [pat(0)], body: "a" }], { a: lit("one") }, ["case", "ch", 0, "w"], { w: lit("pair") }));
start("rules: no rule fits", B, null, ["failure", "f(5)", [3, 0], 3], open([{ patterns: [pat(0, V("x"))], body: "a" }], { a: lit("one") }, P));
start("rules: refused call tries nothing", B, null, ["stop", "work", [2, 0], 3], both(open([{ patterns: [pat(0, V("x"))], body: "a" }], { a: lit("one") }, P), (d) => { d.grant.W = 2; }));
start("rules: content is not the empty tuple", B, null, ["failure", "f(ch.0(5))", [8, 2], 4], open([{ patterns: [pat(0)], body: "a" }], { a: lit("one") }, ["case", "ch", 0, "w"], { w: P }));
start("rules: nobody's first rule, two parameters", B, { r: ["call", "f", ["x", "y"]], x: P, y: lit("pair") }, ["failure", "f(5,⟨5,2⟩)", [4, 0], 4], (d, q) => { q.f = { parameters: ["a", "b"], rules: [{ patterns: [V("x"), pat(0)], body: "k" }], sites: { k: lit("one") } }; });
const fails = (name, sites, paid, n) => start(`failure inside ${name}`, B, sites, ["failure", "f(5)", paid, n], both(s1, (d, q) => { q.f = { parameters: ["q"], rules: [{ patterns: [pat(0)], body: "k" }], sites: { k: lit("one") } }; q.g = { parameters: ["q"], root: "a", sites: { a: ["local", "g.q"] } }; }));
const bad = { c: ["call", "f", ["cx"]], cx: P };
fails("the second field of a tuple", { r: ["tuple", ["x", "c", "y"]], x: P, ...bad, y: P }, [4, 0], 4);
fails("a case", { r: ["case", "ch", 0, "c"], ...bad }, [3, 0], 3);
fails("a subject", { r: ["case_of", "c", "ch", [], "y"], ...bad, y: P }, [3, 0], 3);
fails("a let", { r: ["let", "c", "y"], ...bad, y: P }, [3, 0], 3);
fails("an argument", { r: ["call", "g", ["c"]], ...bad }, [3, 0], 3);
fails("the first operand of add", { r: ["prim", "add", ["c", "y"]], ...bad, y: P }, [3, 0], 3);
fails("the second operand of get", { r: ["get", "y", "c"], ...bad, y: P }, [4, 0], 4);
fails("length", { r: ["length", "c"], ...bad }, [3, 0], 3);
start("failure with a scheduled stop later", B, null, ["failure", "f(5)", [3, 0], 3], both(open([{ patterns: [pat(0)], body: "a" }], { a: lit("one") }, P), sched(["f", "a", 1], "commit")));

// ------------------------------------------------------------------ 7 deep calls and shared values
const down = (tail) => (d, q) => { // f(q) = compare q 0 { greater: f(q-1) or length f(q-1); else q }
  d.pool.z = 0; d.pool.n = 300; d.admissions.h = "n";
  q.d.sites = { r: ["call", "f", ["x"]], x: P };
  q.f = { parameters: ["q"], root: "l", sites: { l: ["case_of", "t", "order", [[2, "g"]], "e"], t: ["prim", "compare", ["a", "b"]], a: ["local", "f.q"], b: lit("z"), e: ["local", "f.q"],
    ...(tail ? { g: ["call", "f", ["m"]] } : { g: ["tuple", ["h"]], h: ["call", "f", ["m"]] }), m: ["prim", "sub", ["u", "v"]], u: ["local", "f.q"], v: lit("one") } };
  d.grant = { W: 1000000, C: 1000000 }; d.selection = ["f", "m", 300];
};
start("deep: 300 calls in last position", B, null, ["result", 0, undefined, 3 + 300 * 7 + 4], down(true)); // each turn: a b t u v m call; end: a b t e
start("deep: 300 calls inside tuples", B, null, ["result", "⟨".repeat(300) + "0" + "⟩".repeat(300), undefined, 3 + 300 * 8 + 4], down(false));
start("deep: runs out of work in the middle", B, null, ["stop", "work"], both(down(false), (d) => { d.grant.W = 5000; }));
start("deep: a loop without end", AB, { r: ["call", "d", ["x"]], x: P }, ["stop", "work", [3001, 0], 3002], (d) => { d.grant.W = 3001; });
start("shared: zero made twice, no zero in the pool", AB, { r: ["let", "s", "t"], s: ["prim", "sub", ["a", "b"]], a: P, b: P, t: ["prim", "sub", ["c", "e"]], c: ["local", "d.r"], e: ["local", "d.r"] },
  result(0, 1 + 2 + 37 + 2 + 23, 2, 7), s1);
start("shared: tuple already in the pool but not reached", AB, { r: ["tuple", ["a", "b"]], a: P, b: lit("two") }, result("⟨5,2⟩", 11, 3, 4));
start("shared: order.0 formed twice", AB, { r: ["tuple", ["a", "b"]], a: ["prim", "compare", ["x", "x"]], x: lit("one"), b: ["prim", "compare", ["y", "y"]], y: P }, ["result", "⟨order.1(⟨⟩),order.1(⟨⟩)⟩", [1 + 2 + 24 + 2 + 36 + 5, 7], 8]);
for (const s of out) console.log(JSON.stringify(s));
