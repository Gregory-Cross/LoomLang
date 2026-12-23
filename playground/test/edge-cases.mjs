/*
 * Small starts for places where the written rules leave a question open or are
 * easy to misread. compare.mjs runs each on both evaluators, which agree on all
 * of them. The numbers are those of ../RULE-NOTES.md.
 * At the end: a3b-pair starts, also with outcomes worked out by hand from the
 * edition.
 */
const start = () => ({
  batch: "E3",
  start: "Edge",
  context: {
    admission: "A0", admission_map: "M0", build: "B0",
    descriptors: { canonical: "K0", hash: "H0", profile: "a3a-pair" },
    export: "b", program: "P", schedule: "no-external-interruption", scope: "serial-root",
  },
  pool: { five: 5, two: 2, empty: ["tuple", []] },
  admissions: { h: "five" },
  offered: ["h"],
  grant: { W: 200, C: 50 },
  declarations: [["ch", 2]],
  program: {
    entry: "d",
    definitions: { d: { parameters: ["p"], root: "n0", sites: { n0: ["prim", "add", ["n1", "n2"]], n1: ["local", "d.p"], n2: ["literal", "two"] } } },
  },
  selection: ["d", "n0", 1],
  builtin_pool: [],
});

export const edgeCases = [];
export const ruleCases = [];
export const nameCases = [];
const add = (name, change, spell = (text) => text) => {
  const document = start();
  change(document);
  edgeCases.push({ name, bytes: Buffer.from(spell(JSON.stringify(document))) });
};
const as = (spell) => [() => {}, spell];
const other = (definition) => (d) => { d.program.definitions.f = { parameters: ["q"], root: "a", sites: { a: ["literal", "empty"] }, ...definition }; };
const wrong = ["case", "nope", 2, 0, "empty"]; // a case of a choice nobody declared
const input = (value, change = () => {}) => (d) => { d.pool.x = value; d.admissions.h = "x"; change(d); };

add("1 no line feed at the end", ...as((t) => t));
add("1 a line feed at the end", ...as((t) => `${t}\n`));
add("1 spaces, tabs and line breaks between the parts", ...as((t) => JSON.stringify(JSON.parse(t), null, "\t").replaceAll("\n", " \r\n")));
add("1 exactly 8,000,000 bytes", ...as((t) => " ".repeat(8000000 - t.length) + t));
add("1 one byte more", ...as((t) => " ".repeat(8000001 - t.length) + t));

const doubled = (levels) => (d) => {
  let last = "empty";
  for (let i = 0; i < levels; i++) {
    d.pool[`t${i}`] = ["tuple", [last, last]];
    last = `t${i}`;
  }
  return last;
};
add("2 input reaching 65,535 places through 15 shared tuples", (d) => { d.admissions.h = doubled(15)(d); });
add("2 input reaching 131,071 places through 16 shared tuples", (d) => { d.admissions.h = doubled(16)(d); });
add("2 the same 16 shared tuples in builtin_pool", (d) => { d.builtin_pool = [doubled(16)(d)]; });

// The two labels of the descriptors are fixed.
for (const profile of ["a3a-pair", "a3b-pair"]) {
  for (const [member, label] of [["canonical", "K1"], ["hash", "H1"], ["canonical", ""], ["hash", "K0"]]) {
    add(`${profile} with the label ${JSON.stringify(label)} as ${member}`, (d) => { Object.assign(d.context.descriptors, { profile, [member]: label }); });
  }
}

add("3 one built-in name declared once", (d) => { d.declarations = [["option", 2]]; });
add("3 one built-in name declared twice", (d) => { d.declarations = [["option", 2], ["option", 2]]; });
add("3 one new name declared three times", (d) => { d.declarations = [["a", 2], ["a", 2], ["a", 3]]; });

add("4 a faulty value listed once in builtin_pool", (d) => { d.pool.x = wrong; d.builtin_pool = ["x"]; });
add("4 the same label listed twice", (d) => { d.pool.x = wrong; d.builtin_pool = ["x", "x"]; });
add("4 the faulty value twice inside the input", input(["tuple", ["y", "y"]], (d) => { d.pool.y = wrong; }));
add("4 the faulty value in the pool, used nowhere", (d) => { d.pool.x = wrong; });

add("5 input of a choice that is declared twice", input(["case", "ch", 3, 0, "empty"], (d) => { d.declarations.push(["ch", 2]); }));
add("5 the same, with a number not below its own count", input(["case", "ch", 3, 3, "empty"], (d) => { d.declarations.push(["ch", 2]); }));
add("5 forming a case of a choice that is declared twice", (d) => {
  d.declarations.push(["ch", 3]);
  d.program.definitions.d.sites = { n0: ["case", "ch", 9, "n1"], n1: ["local", "d.p"] };
});

add("6 a parameter named like a site of its definition", other({ parameters: ["a"] }));
add("6 a parameter named entry", other({ parameters: ["entry"] }));
add("6 a definition named entry", (d) => { d.program.definitions.entry = { parameters: ["q"], root: "a", sites: { a: ["local", "entry.q"] } }; });
add("6 a rule variable named entry", other({ root: undefined, rules: [{ patterns: [["var", "entry"]], body: "a" }] }));

add("7 a definition without parameters that is never called", other({ parameters: [] }));
add("7 the same definition, called", (d) => { other({ parameters: [] })(d); d.program.definitions.d.sites = { n0: ["call", "f", []] }; });

add("8 both operands of add are one site", (d) => { d.program.definitions.d.sites = { n0: ["prim", "add", ["n1", "n1"]], n1: ["local", "d.p"] }; });
add("8 both operands of get are one site", (d) => { d.program.definitions.d.sites = { n0: ["get", "n1", "n1"], n1: ["local", "d.p"] }; });

add("9 work runs out where the digits of the sum are known from the sizes", input(["natural", 2, "11"], (d) => { d.grant.W = 20; }));
add("9 work runs out where they are not", (d) => { d.grant.W = 20; });

add("10 an analysis with one gap in its branches", (d) => {
  d.program.definitions.d.sites = { n0: ["case_of", "n1", "ch", [[0, "n2"]], null], n1: ["local", "d.p"], n2: ["local", "d.n0.b0"] };
  d.selection = ["d", "n1", 1];
});

// E3-d: only the top entry has a price, so linked-exact cannot select this one.
add("the entry of another definition is selected", (d) => { other({})(d); d.selection = ["f", "entry", 1]; });

// ------------------------------------------------- a3b-pair, worked by hand

const addRule = (name, expected, change) => {
  const document = start();
  document.context.descriptors.profile = "a3b-pair";
  change(document, document.program.definitions);
  ruleCases.push({ name, expected, bytes: Buffer.from(JSON.stringify(document)) });
};
const gives = (result, work, construction) => ({ paid: [BigInt(work), BigInt(construction)], outcome: { result } });
// The words of the playground's own message: another refusal does not count.
const refusal = { refusal: "may not be a case analysis" };

// An analysis of the local `of`, as the site `name` and its parts.
const analysis = (name, of) => ({ [name]: ["case_of", `${name}s`, "ch", [[0, `${name}b`]], `${name}e`], [`${name}s`]: ["local", of], [`${name}b`]: ["literal", "two"], [`${name}e`]: ["literal", "two"] });

// E3-d, B14: no analysis as an operand of add, sub, compare, get or length.
addRule("compare with an analysis as its second operand", refusal, (_, all) => { all.d.sites = { n0: ["prim", "compare", ["n1", "a"]], n1: ["local", "d.p"], ...analysis("a", "d.p") }; });
addRule("length of an analysis in a branch", refusal, (d, all) => { d.selection = ["d", "n1", 1]; all.d.sites = { n0: ["case_of", "n1", "ch", [[0, "n"]], "n2"], n1: ["local", "d.p"], n2: ["literal", "two"], n: ["length", "a"], ...analysis("a", "d.n0.b0") }; });
addRule("length of an analysis in an else", refusal, (d, all) => { d.selection = ["d", "n1", 1]; all.d.sites = { n0: ["case_of", "n1", "ch", [[0, "n2"]], "n"], n1: ["local", "d.p"], n2: ["literal", "two"], n: ["length", "a"], ...analysis("a", "d.p") }; });
// E3-d checks the operands only when there is no ground for a report.
addRule("length of an analysis and no grant of construction", { cause: "missing-required-grant" }, (d, all) => { delete d.grant.C; all.d.sites = { n0: ["length", "a"], ...analysis("a", "d.p") }; });
addRule("get from an analysis", refusal, (_, all) => { all.d.sites = { n0: ["get", "a", "n1"], n1: ["literal", "two"], ...analysis("a", "d.p") }; });
addRule("length of an analysis", refusal, (_, all) => { all.d.sites = { n0: ["length", "a"], ...analysis("a", "d.p") }; });
addRule("sub from an analysis in the body of a let", refusal, (_, all) => { all.d.sites = { n0: ["prim", "sub", ["l", "n1"]], n1: ["literal", "two"], l: ["let", "n2", "a"], n2: ["local", "d.p"], ...analysis("a", "d.l") }; });
const lengthOfAnalysis = { parameters: ["q"], root: "n", sites: { n: ["length", "a"], ...analysis("a", "f.q") } };
addRule("length of an analysis in a definition that is called", refusal, (_, all) => {
  all.f = lengthOfAnalysis;
  all.d.sites = { n0: ["call", "f", ["n1"]], n1: ["local", "d.p"] };
});
// entry 1, two reads 2, add of widths 3 and 2: 5+4+16+8 = 33, answer 7 has three digits
addRule("the same in a definition that nobody calls", gives(7n, 36, 3), (_, all) => { all.f = lengthOfAnalysis; });

const calls = (all, rules, sites, argument) => {
  all.f = { parameters: ["q"], rules, sites };
  all.d.sites = { n0: ["call", "f", ["n1"]], ...argument };
};
const five = { n1: ["local", "d.p"] };
const inRule = (rule) => ({ a0: ["literal", "two"], n: ["length", "a"], ...analysis("a", `f.r${rule}.x`) });
addRule("length of an analysis in the first rule that takes everything", refusal, (_, all) => {
  calls(all, [{ patterns: [["con", "ch", 0, []]], body: "a0" }, { patterns: [["var", "x"]], body: "n" }], inRule(1), five);
});
// entry 1, read 1, call 1, literal 1
addRule("the same in a rule after that one", gives(2n, 4, 0), (_, all) => {
  calls(all, [{ patterns: [["var", "y"]], body: "a0" }, { patterns: [["var", "x"]], body: "n" }], inRule(1), five);
});

// E3-c: a constructor pattern without a child needs the empty tuple as payload.
const bare = [{ patterns: [["con", "ch", 0, []]], body: "yes" }, { patterns: [["var", "x"]], body: "no" }];
const answers = { yes: ["literal", "two"], no: ["literal", "five"] };
// entry 1, empty tuple (1,1), case (1+2,2), call 1, literal 1
addRule("ch.0(⟨⟩) fits a pattern without a child", gives(2n, 7, 3), (_, all) => { calls(all, bare, answers, { n1: ["case", "ch", 0, "n2"], n2: ["tuple", []] }); });
// entry 1, read 1, case (3+2,2), call 1, literal 1
addRule("ch.0(5) does not", gives(5n, 9, 2), (_, all) => { calls(all, bare, answers, { n1: ["case", "ch", 0, "n2"], n2: ["local", "d.p"] }); });
// entry 1, read 1, tuple (3+1+1,2), case (1+2,2), call 1, literal 1
addRule("ch.0(⟨5⟩) does not either", gives(5n, 12, 4), (_, all) => { calls(all, bare, answers, { n1: ["case", "ch", 0, "n2"], n2: ["tuple", ["n3"]], n3: ["local", "d.p"] }); });

// E3-d: a choice without cases is covered without a branch. entry 1, read 1
addRule("an analysis without branches for a choice of count zero", gives("option.0(⟨⟩)", 2, 0), (d, all) => {
  d.declarations.push(["never", 0]);
  all.d.sites = { n0: ["case_of", "n1", "never", [], null], n1: ["local", "d.p"] };
  d.selection = ["d", "n1", 1];
});

// ------------------------------------------------------ names, worked by hand
// The k-th value formed in a run is value k. `expected` has for each step the
// name of the value it gives and, if the step forms it, the names of its slots.

const formed = (k) => ["formed", BigInt(k)];
const uses = (value) => ({ value, formed: null });
const forms = (k, ...slots) => ({ value: formed(k), formed: slots });
const nothing = null; // the entry, a call, and a step that is not paid
const addNames = (name, expected, sites, change = () => {}) => {
  const document = start();
  Object.assign(document.context.descriptors, { profile: "a3b-pair" });
  Object.assign(document.pool, { seven: 7, zero: 0 });
  document.program.definitions.d.sites = sites;
  document.grant = { W: 500, C: 100 };
  change(document, document.program.definitions);
  nameCases.push({ name, expected, bytes: Buffer.from(JSON.stringify(document)) });
};
const x = ["local", "d.p"];
const two = ["literal", "two"];
const sum = (n) => ({ [n]: ["prim", "add", [`${n}x`, `${n}y`]], [`${n}x`]: x, [`${n}y`]: two });

addNames("names: 5+2 twice, with a 7 in the pool", [nothing, uses("five"), uses("two"), forms(1), uses("five"), uses("two"), forms(2), forms(3, formed(1), formed(2))],
  { n0: ["tuple", ["s", "t"]], ...sum("s"), ...sum("t") });
// Slots with equal contents, the later one first; then the field that get gives.
const pair = { n0: ["let", "a", "m"], a: ["tuple", ["a1"]], a1: x, m: ["let", "b", "body"], b: ["tuple", ["b1"]], b1: x };
const twins = [nothing, uses("five"), forms(1, "five"), uses("five"), forms(2, "five")];
addNames("names: two equal tuples, exchanged", [...twins, uses(formed(2)), uses(formed(1)), forms(3, formed(2), formed(1))],
  { ...pair, body: ["tuple", ["l", "r"]], l: ["local", "d.m"], r: ["local", "d.n0"] }, (d) => { d.selection = ["d", "a", 1]; });
addNames("names: get keeps the name of the field", [...twins, uses(formed(2)), uses(formed(1)), forms(3, formed(2), formed(1)), uses(["canonical", "natural-zero"]), uses(formed(2)), forms(4, formed(2))],
  { ...pair, body: ["tuple", ["g"]], g: ["get", "t", "z"], t: ["tuple", ["l", "r"]], z: ["literal", "zero"], l: ["local", "d.m"], r: ["local", "d.n0"] }, (d) => { d.selection = ["d", "a", 1]; });
addNames("names: a zero from the document and one that is formed", [nothing, uses(["canonical", "natural-zero"]), uses("two"), uses("five"), forms(1), forms(2, ["canonical", "natural-zero"], formed(1))],
  { n0: ["tuple", ["z", "s"]], z: ["literal", "zero"], s: ["prim", "sub", ["t", "f"]], t: two, f: x });
addNames("names: a wrong kind takes no number", [nothing, uses("empty"), uses("five"), uses(["builtin", "none"]), uses("five"), uses("five"), forms(1, "empty"), forms(2, ["builtin", "none"], formed(1))],
  { n0: ["tuple", ["w", "c"]], w: ["prim", "add", ["e", "f"]], e: ["literal", "empty"], f: x, c: ["prim", "compare", ["g", "h"]], g: x, h: x });
addNames("names: a length equal to a number of the document", [nothing, uses("five"), uses("five"), forms(1, "five", "five"), forms(2)],
  { n0: ["length", "t"], t: ["tuple", ["l", "r"]], l: x, r: x });
addNames("names: a refused formation takes no number", [nothing, uses("five"), uses("two"), forms(1), nothing],
  { n0: ["tuple", ["s"]], ...sum("s") }, (d) => { d.grant.C = 3; });
for (const [after, last] of [["before-quote", nothing], ["hold", nothing], ["commit", forms(2, formed(1))]]) {
  addNames(`names: a formation interrupted at ${after}`, [nothing, uses("five"), uses("two"), forms(1), last],
    { n0: ["tuple", ["s"]], ...sum("s") }, (d) => { d.context.schedule = { after, cause: "test", selection: ["d", "n0", 1] }; });
}
