/* One small start for each planted fault that the E3 files do not notice. Writes ../unnoticed/*.json.
 * The expected answers in ../unnoticed/EXPECTED.tsv were worked out from the pages. */
"use strict";
const fs = require("node:fs"), dir = process.argv[2];
const doc = (start, profile, sites, more = () => {}) => {
  const d = { batch: "PR1", start, context: { admission: "A0", admission_map: "M0", build: "B0", descriptors: { canonical: "K0", hash: "H0", profile }, export: "b", program: "P", schedule: "no-external-interruption", scope: "serial-root" },
    pool: { five: 5, two: 2, one: 1, pair: ["tuple", ["five", "two"]] }, admissions: { h: "five" }, offered: ["h"], grant: { W: 60, C: 10 }, declarations: [["ch", 2]],
    program: { entry: "d", definitions: { d: { parameters: ["p"], root: "r", sites } } }, selection: ["d", "entry", 1], builtin_pool: [] };
  more(d, d.program.definitions); fs.writeFileSync(`${dir}/${start}.json`, JSON.stringify(d) + "\n");
};
const p = () => ["local", "d.p"], A = "a3a-pair", B = "a3b-pair";
const an = (of) => ({ a: ["case_of", "as", "ch", [[0, "ab"]], "ae"], as: ["local", of], ab: ["literal", "one"], ae: ["literal", "two"] });
const long = { parameters: ["q"], root: "r", sites: { r: ["length", "a"], ...an("f.q") } };
const call = { r: ["call", "f", ["x"]], x: p() };
doc("GetSecondField", A, { r: ["get", "t", "i"], t: ["literal", "pair"], i: ["literal", "one"] });
doc("SelectVisit2", A, { r: ["tuple", ["a", "b"]], a: ["call", "f", ["x"]], x: p(), b: ["call", "f", ["y"]], y: ["literal", "pair"] }, (d, q) => { q.f = { parameters: ["q"], root: "r", sites: { r: ["case", "ch", 0, "z"], z: ["local", "f.q"] } }; d.selection = ["f", "r", 2]; });
doc("CompareAnalysis", B, { r: ["prim", "compare", ["x", "a"]], x: p(), ...an("d.p") });
doc("GetAnalysis", B, { r: ["get", "x", "a"], x: ["literal", "pair"], ...an("d.p") });
doc("LengthAnalysis", B, { r: ["length", "a"], ...an("d.p") });
doc("CalledAnalysis", B, call, (d, q) => { q.f = long; });
doc("UncalledAnalysis", B, { r: p() }, (d, q) => { q.f = long; });
const rules = (n) => (d, q) => { q.f = { parameters: ["q"], rules: [{ patterns: [["var", "x"]], body: n ? "k" : "l" }, { patterns: [["var", "y"]], body: n ? "l" : "k" }], sites: { k: ["literal", "two"], l: ["length", "a"], ...an(n ? "f.r1.y" : "f.r0.x") } }; };
doc("FirstOpenRule", B, call, rules(0));
doc("AfterOpenRule", B, call, rules(1));
const bare = (d, q) => { q.f = { parameters: ["q"], rules: [{ patterns: [["con", "ch", 0, []]], body: "k" }, { patterns: [["var", "y"]], body: "l" }], sites: { k: ["literal", "one"], l: ["literal", "two"] } }; };
doc("BareChildNumber", B, { r: ["call", "f", ["c"]], c: ["case", "ch", 0, "x"], x: p() }, bare);
doc("BareChildTuple", B, { r: ["call", "f", ["c"]], c: ["case", "ch", 0, "x"], x: ["literal", "pair"] }, bare);
doc("NoCases", B, { r: ["case_of", "s", "never", [], null], s: p() }, (d) => { d.declarations.push(["never", 0]); });
