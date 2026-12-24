// node long.cjs PLAYGROUND [PICTURES]   In Chromium: how long one press of "To the end" holds the page, what it says, and how much memory stays.
"use strict";
const path = require("node:path"), { chromium } = require("playwright");
const [folder, pictures] = process.argv.slice(2);
const raw = (d) => JSON.stringify(d, (_, v) => (typeof v === "bigint" ? JSON.rawJSON(v.toString()) : v));
const start = (pool, input, definitions, W = 10n ** 18n, C = 10n ** 15n, profile = "a4-pair") => raw({
  batch: "long", start: "s", context: { admission: "A", admission_map: "M", build: "B", descriptors: { canonical: "K0", hash: "H0", profile }, export: "b", program: "P", schedule: "no-external-interruption", scope: "serial-root" },
  pool, admissions: { h: input }, offered: ["h"], builtin_pool: [], grant: { W, C }, declarations: [], program: { entry: "d", definitions }, selection: ["d", "n", 1] });
const two = (op) => ({ d: { parameters: ["x"], root: "n", sites: { n: ["prim", op, ["a", "b"]], a: ["local", "d.x"], b: ["literal", "y"] } } });
// f(m, s) = m > 0 ? f(m - 1, s op y) : s, begun with s = y
const loop = (op, wait = false) => ({ d: { parameters: ["x"], root: "n", sites: { n: ["call", "f", ["a", "b"]], a: ["local", "d.x"], b: ["literal", "y"] } },
  f: { parameters: ["m", "s"], root: "k", sites: { k: ["case_of", "c", "order", [[2, wait ? "w" : "again"]], "end"], c: ["prim", "compare", ["i", "z"]], i: ["local", "f.m"], z: ["literal", "zero"], end: ["local", "f.s"],
    ...(wait && { w: ["prim", "add", ["again", "v"]], v: ["literal", "one"] }),
    again: ["call", "f", ["less", "more"]], less: ["prim", "sub", ["j", "o"]], j: ["local", "f.m"], o: ["literal", "one"], more: ["prim", op, ["t", "p"]], t: ["local", "f.s"], p: ["literal", "y"] } } });
const big = (n) => (1n << BigInt(n)) - 1n;
const cases = {
  "short loop, edition 4, 8,000 turns (80,008 steps)": [start({ n: 8000, one: 1, zero: 0, y: 3 }, "n", loop("xor")), 4],
  "the same loop, 100,000 turns (a million steps)": [start({ n: 100000, one: 1, zero: 0, y: 3 }, "n", loop("xor")), 14],
  "the same as edition 3 with add, 100,000 turns": [start({ n: 100000, one: 1, zero: 0, y: 3 }, "n", loop("add"), undefined, undefined, "a3b-pair"), 4],
  "a loop that waits inside an operation, 100,000 turns": [start({ n: 100000, one: 1, zero: 0, y: 3 }, "n", loop("xor", true)), 4],
  "loop with numbers of 1,000,000 digits": [start({ n: 100000, one: 1, zero: 0, y: big(1000000) - 6n }, "n", loop("xor")), 3],
  "the same, 100,000 digits": [start({ n: 100000, one: 1, zero: 0, y: big(100000) - 6n }, "n", loop("xor")), 3],
  "loop of or with 1,000,000 digits: each turn makes a new long value": [start({ n: 100000, one: 1, zero: 0, y: big(1000000) - 6n }, "n", loop("or")), 40],
  "one product, 500,000 by 500,000 digits": [start({ x: big(500000) - 2n, y: big(500000) - 6n }, "x", two("mul")), 2],
  "one division, 1,000,000 by 500,000 digits": [start({ x: big(1000000) - 2n, y: big(500000) / 3n }, "x", two("divmod")), 2],
  "largest document: product of two numbers of 3,900,000 decimal digits": [start({ x: BigInt("7".repeat(3900000)), y: BigInt("3".repeat(3900000)) }, "x", two("mul")), 2],
  "largest document: division of 7,000,000 decimal digits by 900,000": [start({ x: BigInt("7".repeat(7000000)), y: BigInt("3".repeat(900000)) }, "x", two("divmod")), 2],
  "one shift, 1 by 999,999": [start({ x: 1, y: 999999 }, "x", two("shl")), 2],
  "one shift, 1 by 2,000,000": [start({ x: 1, y: 2000000 }, "x", two("shl")), 2],
};
(async () => {
  const only = process.env.ONLY, browser = await chromium.launch({ args: ["--enable-precise-memory-info", "--js-flags=--expose-gc"] });
  console.log(`Chromium ${browser.version()}, ${path.basename(path.dirname(path.resolve(folder)))}/playground`);
  let shot = 0;
  await Promise.all([0, 1].map(async (w) => { for (const [i, [name, [doc, presses]]] of Object.entries(cases).entries()) {
    if (i % 2 !== w || (only && !name.includes(only))) continue;
    const page = await browser.newPage({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 2 }); let crashed = false; page.on("crash", () => { crashed = true; });
    const lines = [name];
    try {
      await page.goto("file://" + path.resolve(folder, "index.html"));
      const press = (id, text) => page.evaluate(([id, text]) => { if (text) document.getElementById("document").value = text; const t = performance.now(); document.getElementById(id).click(); document.body.getBoundingClientRect(); const ms = performance.now() - t;
        globalThis.gc?.(); return { ms: Math.round(ms), mb: Math.round(performance.memory.usedJSHeapSize / 2 ** 20), at: document.getElementById("position").textContent, out: document.getElementById("outcome").hidden ? "" : document.getElementById("outcome").textContent, off: document.getElementById("last").disabled }; }, [id, text]);
      let r = await press("load", doc); lines.push(`  load: ${r.ms} ms`);
      for (let k = 0; k < presses && !r.off; k++) { r = await Promise.race([press("last"), new Promise((_, no) => setTimeout(() => no(new Error("no answer within 40 s")), 40000))]); lines.push(`  press ${k + 1}: ${r.ms} ms, ${r.mb} MB held, "${r.at}" ${r.out.length > 230 ? `${r.out.slice(0, 80)}… (${r.out.length} characters)` : r.out}`); }
      if (r.off) { const b = await press("back"); lines.push(`  one step back: ${b.ms} ms`); await press("forward"); }
      if (pictures && /100,000 turns \(a million/.test(name)) await page.screenshot({ path: path.join(pictures, `long-${++shot}.png`), fullPage: false });
    } catch (e) { lines.push(`  ${crashed ? "THE PAGE CRASHED" : `STOPPED ANSWERING: ${e.message.split("\n")[0]}`}`); }
    console.log(lines.join("\n")); await page.close().catch(() => {});
  } }));
  await browser.close();
})();
