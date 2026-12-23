/* What the page writes for names with characters that cannot be seen or that turn the direction.
 * Usage: node names.cjs PAGE_FOLDER . Prints one line per point: ok or PROBLEM.
 * node names.cjs --starts prints the same documents as starts for the review's compare.cjs. */
"use strict";
const { chromium } = require("playwright"), path = require("node:path");
const ctx = (profile = "a3b-pair", schedule = "no-external-interruption", x = "") => ({ admission: "A0" + x, admission_map: "M0" + x, build: "B0" + x, descriptors: { canonical: "K0", hash: "H0", profile }, export: "b", program: "P" + x, schedule, scope: "serial-root" });
const doc = (o) => JSON.stringify({ batch: "B" + (o.x ?? ""), start: "S" + (o.x ?? ""), context: ctx(o.profile, o.schedule, o.x), pool: o.pool, admissions: { h: o.input }, offered: ["h"], grant: o.grant ?? { W: 9876, C: 5432 }, declarations: o.decl ?? [], program: { entry: "d", definitions: o.defs }, selection: o.sel ?? ["d", "entry", 1], builtin_pool: [] });
// One program with the mark X at the end of every kind of name: definition, parameter, site, let, branch and rule variable, choice, label.
const all = (X, change = {}) => doc({ x: X, pool: { ["n" + X]: 1234, ["one" + X]: 1 }, input: "n" + X, decl: [["ch" + X, 2]], sel: ["f" + X, "w" + X, 1], ...change, defs: {
  d: { parameters: ["p" + X], root: "l" + X, sites: { ["l" + X]: ["let", "c", "k"], c: ["case", "ch" + X, 1, "r"], r: ["local", "d.p" + X], k: ["case_of", "s" + X, "ch" + X, [[1, "go"]], "z"], ["s" + X]: ["local", "d.l" + X], z: ["literal", "one" + X],
    go: ["call", "f" + X, ["g1", "g2"]], g1: ["local", "d.k.b0"], g2: ["local", "d.l" + X] } },
  ["f" + X]: { parameters: ["a" + X, "b" + X], rules: [{ patterns: [["var", "u" + X], ["con", "ch" + X, change.fail ? 0 : 1, [["var", "v" + X]]]], body: "w" + X }], sites: { ["w" + X]: ["tuple", ["w1", "w2", "w3"]], w1: ["local", `f${X}.r0.u${X}`], w2: ["local", `f${X}.r0.v${X}`], w3: ["case", "ch" + X, 0, "w4"], w4: ["literal", "one" + X] } } } });
const MARKS = { "U+202E": "\u202e", "U+2067": "\u2067", "U+200F": "\u200f", "U+061C": "\u061c", "U+200B": "\u200b", "U+00AD": "\u00ad", "U+FEFF": "\ufeff", "U+2028": "\u2028", "U+00A0": "\u00a0", "U+3164": "\u3164", "U+FE0F": "\ufe0f", "U+E0041": "\u{e0041}", "U+0085": "\u0085", "U+2800": "\u2800" };
const RTL = { Hebrew: "\u05d0\u05d1\u05d2", Arabic: "\u0627\u0644\u0641", "Arabic digits": "\u0661\u0662", Adlam: "\u{1e900}\u{1e901}" };
if (process.argv[2] === "--starts") {
  const put = (name, text) => console.log(JSON.stringify({ name, text }));
  for (const [name, X] of Object.entries({ ...MARKS, ...RTL, "combining stroke": "\u0338", "e and accent": "e\u0301", "one letter": "\u00e9" })) { put(name + " run", all(X)); put(name + " fail", all(X, { fail: true })); put(name + " cut", all(X, { schedule: { selection: ["f" + X, "w" + X, 1], after: "commit", cause: "why" + X } })); put(name + " report", all(X, { decl: [] })); put(name + " two", all(X, { decl: [["ch" + X, 2], ["ch" + X, 2]] })); put(name + " local", all(X).replace(`["local","d.p${X}"]`, `["local","d.q${X}"]`)); }
  // Sentences that main's newer EDITION.md (feefe95) adds or makes plainer.
  const D = (change) => { const o = JSON.parse(all("")); change(o, o.program.definitions); return JSON.stringify(o); };
  put("new page: a site on no path", D((o, d) => { d.d.sites.stray = ["literal", "one"]; }));
  put("new page: a site on no path in an unused definition", D((o, d) => { d.g = { parameters: ["a"], root: "r", sites: { r: ["local", "g.a"], stray: ["literal", "one"] } }; }));
  put("new page: definition without parameters, never called", D((o, d) => { d.g = { parameters: [], root: "r", sites: { r: ["literal", "one"] } }; }));
  put("new page: a call of it that no run reaches", D((o, d) => { d.g = { parameters: [], root: "r", sites: { r: ["literal", "one"] } }; d.h = { parameters: ["a"], root: "r", sites: { r: ["call", "g", []] } }; }));
  put("new page: option/2 declared twice", D((o) => { o.declarations.push(["option", 2], ["option", 2]); }));
  put("new page: a label twice in builtin_pool", D((o) => { o.pool.e = ["tuple", []]; o.builtin_pool = ["e", "e"]; }));
  put("new page: blanks before and after the document", " \t\r\n" + all("") + " \t\r\n");
  put("new page: choice of count zero, constructor and no branch", D((o, d) => { o.declarations.push(["zero", 0]); d.g = { parameters: ["a"], root: "r", sites: { r: ["case", "zero", 0, "s"], s: ["case_of", "t", "zero", [], null], t: ["local", "g.a"] } }; }));
  put("new page: a site reached again inside its own operand", JSON.stringify({ ...JSON.parse(doc({ pool: { n: 3, zero: 0, one: 1 }, input: "n", sel: ["d", "sum", 2], defs: { d: { parameters: ["p"], root: "look", sites: { look: ["case_of", "t", "order", [[2, "sum"]], "out"], t: ["prim", "compare", ["a", "b"]], a: ["local", "d.p"], b: ["literal", "zero"], out: ["literal", "zero"], sum: ["prim", "add", ["again", "o"]], o: ["literal", "one"], again: ["call", "d", ["less"]], less: ["prim", "sub", ["c", "e"]], c: ["local", "d.p"], e: ["literal", "one"] } } } })) }));
  process.exit();
}
(async () => {
  const browser = await chromium.launch({ args: ["--no-sandbox"] }), p = await browser.newPage({ viewport: { width: 1200, height: 900 } }), errors = [];
  p.on("pageerror", (e) => errors.push(e.message)); await p.goto("file://" + path.resolve(process.argv[2], "index.html"));
  const say = (good, name, seen = "") => console.log(`${good ? "ok     " : "PROBLEM"} ${name}: ${String(seen).slice(0, 230)}`);
  const load = (t) => p.evaluate((t) => { document.getElementById("document").value = t; document.getElementById("load").click(); }, t);
  const click = (id) => p.evaluate((id) => document.getElementById(id).click(), id);
  // Every text node and attribute of the page, the script texts left out, after every step.
  const found = (mark) => p.evaluate((mark) => { const hits = [], where = (n) => n.closest?.("[id]")?.id; const w = document.createTreeWalker(document.documentElement, 5); for (let n; (n = w.nextNode());) { if (n.nodeType === 3) { if (n.parentElement.tagName !== "SCRIPT" && n.data.includes(mark)) hits.push(where(n.parentElement)); } else for (const a of n.attributes) if (a.value.includes(mark)) hits.push("attribute " + a.name); } return hits; }, mark);
  const walk = async (mark) => { const hits = await found(mark); for (let i = 0; i < 40 && !(await p.evaluate(() => document.getElementById("run").hidden || document.getElementById("forward").disabled)); i++) { await click("forward"); hits.push(...await found(mark)); } return hits; };
  const text = (id) => p.evaluate((id) => document.getElementById(id).hidden ? "" : document.getElementById(id).textContent, id);
  // The characters of a piece of the page as they stand from left to right, line by line.
  const drawn = (selector) => p.evaluate((selector) => { const out = []; for (const root of document.querySelectorAll(selector)) { const w = document.createTreeWalker(root, 4); for (let n; (n = w.nextNode());) { const chars = [...n.data]; let i = 0; for (const c of chars) { const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i += c.length); for (const b of [r.getClientRects()[0]]) if (b?.width > 0 && c.trim()) out.push([Math.round((b.top + b.height / 2) / 8), b.left, c]); } } } const all = out.map((x) => x[2]).join(""); const seen = [...out].sort((a, b) => Math.abs(a[0] - b[0]) > 1 ? a[0] - b[0] : a[1] - b[1]).map((x) => x[2]).join(""); return { all, seen }; }, selector);
  await p.evaluate(() => { document.getElementById("linked").checked = true; });
  const hits = {}; let ends = 0;
  for (const [name, X] of Object.entries(MARKS)) {
    const ways = { run: all(X), fail: all(X, { fail: true }), cut: all(X, { schedule: { selection: ["f" + X, "w" + X, 1], after: "commit", cause: "why" + X } }), short: all(X, { grant: { W: 9, C: 5432 } }),
      report: all(X, { decl: [] }), two: all(X, { decl: [["ch" + X, 2], ["ch" + X, 2]] }), select: all(X, { sel: ["f" + X, "zz" + X, 1] }), profile: all(X, { profile: "a" + X }), json: all(X).replace(/^\{/, `{"q${X}":1,"q${X}":2,`), member: all(X).replace(/^\{/, `{"q${X}":1,`), local: all(X).replace(`["local","d.p${X}"]`, `["local","d.q${X}"]`), after: all(X) + X };
    for (const [way, t] of Object.entries(ways)) { await p.evaluate((on) => { document.getElementById("linked").checked = on; }, way !== "cut"); await load(t); const h = await walk(X); if (h.length) (hits[name] ??= new Set()).add(way + "@" + [...new Set(h)].join("+")); if (await text("outcome") || await text("problem")) ends++; if ((await p.inputValue("#document")) !== t && X !== "\u2028") say(false, "the text box keeps the text", name + way); }
    // the file name
    await p.evaluate(async ([t, n]) => { const d = new DataTransfer(); d.items.add(new File([t], n)); const f = document.getElementById("file"); document.getElementById("about").textContent = ""; f.files = d.files; f.dispatchEvent(new Event("change")); while (!document.getElementById("about").textContent) await new Promise((r) => setTimeout(r, 2)); }, [all(X), "f" + X + ".json"]);
    const h = await found(X); if (h.length) (hits[name] ??= new Set()).add("file name");
  }
  say(!Object.keys(hits).length, `14 marks, 12 documents and a file name each (${ends} ended with a message): places where the mark itself reaches the page`, Object.entries(hits).map(([k, v]) => `${k} ${[...v].length} kinds`).join(", ") || "none"); if (Object.keys(hits).length) console.log("        first:", [...Object.values(hits)[0]].join(" | ").slice(0, 300));
  // Names that differ only in a hidden character stay two names.
  await p.evaluate(() => { document.getElementById("linked").checked = false; });
  const Z = "\u200b";
  await load(doc({ pool: { n: 7, ["n" + Z]: 1234 }, input: "n", decl: [["c", 2], ["c" + Z, 3]], defs: { d: { parameters: ["p", "p" + Z].slice(0, 1), root: "t", sites: { t: ["tuple", ["a", "b", "c"]], a: ["call", "f", ["x"]], b: ["call", "f" + Z, ["y"]], c: ["case_of", "e", "c", [[2 - 1, "in"]], "out"], x: ["local", "d.p"], y: ["local", "d.p"], e: ["case", "c" + Z, 1, "e1"], e1: ["local", "d.p"], in: ["literal", "n"], out: ["literal", "n"] } }, f: { parameters: ["a"], root: "r", sites: { r: ["literal", "n"] } }, ["f" + Z]: { parameters: ["a"], root: "r", sites: { r: ["literal", "n" + Z] } } } }));
  await click("last"); const two = await text("outcome"); say(two.includes("⟨7,1234,option.0(⟨⟩)⟩"), "f and f+U+200B are two functions, c and c+U+200B two choices", two || await text("problem"));
  for (const [name, X] of Object.entries(RTL)) { await p.evaluate(() => { document.getElementById("linked").checked = true; }); await load(all(X)); await click("last"); const bad = [];
    for (const s of ["#outcome p:first-child", "#outcome p:last-child", "#allowances", "#step dd:nth-of-type(1)", "#step dd:nth-of-type(2)", "#log tr.current td:nth-child(2)", "#log tr.current td:nth-child(3)"]) { const { all: a, seen } = await drawn(s); if (a !== seen) bad.push(`${s} ${a} IS SEEN AS ${seen}`); }
    await load(all(X, { sel: ["f" + X, "z" + X, 1] })); { const { all: a, seen } = await drawn("#problem"); if (a !== seen) bad.push("#problem"); }
    say(!bad.length, `${name} letters: order on the screen`, bad.length ? `${bad.length} places; ${bad[0]}` : "as written"); }
  // Very long names, at 320 pixels.
  await p.setViewportSize({ width: 320, height: 700 });
  const over = () => p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  for (const [name, X] of Object.entries({ "5000 letters": "m".repeat(5000), "1000 U+202E": "\u202e".repeat(1000), "1000 Hebrew letters": "\u05d0".repeat(1000), "100 joined emoji": "\u{1f469}\u200d\u{1f4bb}".repeat(100) })) for (const [way, t] of [["run", all(X)], ["failure", all(X, { fail: true })], ["refusal", all(X, { sel: ["f" + X, "z" + X, 1] })], ["tool error", all(X, { profile: "a" + X })]]) {
    const t0 = Date.now(); await load(t); let worst = await over(); if (way !== "refusal" && way !== "tool error") for (let i = 0; i < 25 && !(await p.evaluate(() => document.getElementById("forward").disabled)); i++) { await click("forward"); worst = Math.max(worst, await over()); }
    say(worst <= 0, `320 px, ${name}, ${way}`, `page wider than the screen by ${worst} px, ${Date.now() - t0} ms, ${(await text("outcome") || await text("problem")).slice(0, 60)}`); }
  say(errors.length === 0, "exceptions", errors.length + " " + (errors[0] ?? "")); await browser.close();
})();
