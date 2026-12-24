// node browser.cjs FOLDER_OF_THE_PAGE PICTURES   Both editions, one start of each kind of ending, the page's limits, one narrow window.
"use strict";
const { chromium } = require("playwright"), path = require("node:path"), [folder, pictures] = process.argv.slice(2); let bad = 0;
const doc = ({ op = "divmod", x = 17, y = 5, W = 300, C = 40, profile = "a4-pair", schedule = "no-external-interruption", definitions, pool, grant }) => JSON.stringify({ batch: "b", start: "s", context: { admission: "A", admission_map: "M", build: "B", descriptors: { canonical: "K0", hash: "H0", profile }, export: "b", program: "P", schedule, scope: "serial-root" },
  pool: pool ?? { x, y }, admissions: { h: "x" }, offered: ["h"], builtin_pool: [], grant: grant ?? { W, C }, declarations: [], program: { entry: "d", definitions: definitions ?? { d: { parameters: ["p"], root: "r", sites: { r: ["prim", op, ["a", "b"]], a: ["local", "d.p"], b: ["literal", "y"] } } } }, selection: ["d", "r", 1] }, (_, v) => (typeof v === "bigint" ? JSON.rawJSON(String(v)) : v));
const endless = { d: { parameters: ["p"], root: "r", sites: { r: ["call", "f", ["a"]], a: ["local", "d.p"] } }, f: { parameters: ["m"], root: "k", sites: { k: ["call", "f", ["l"]], l: ["local", "f.m"] } } };
const norule = { d: { parameters: ["p"], root: "r", sites: { r: ["call", "f", ["a"]], a: ["local", "d.p"] } }, f: { parameters: ["m"], rules: [{ patterns: [["con", "option", 1, [["var", "v"]]]], body: "l" }], sites: { l: ["local", "f.r0.v"] } } };
const stop = (after) => ({ selection: ["d", "r", 1], after, cause: "asked" });
const cases = [];
for (const profile of ["a3b-pair", "a4-pair"]) cases.push(
  ["result", { profile, op: "add" }, /^Result: 22/, "good"], ["work ran out", { profile, op: "add", W: 20 }, /^Stopped: not enough work/, "bad"], ["construction ran out", { profile, op: "add", C: 2 }, /^Stopped: not enough construction/, "bad"],
  ["interrupted", { profile, op: "add", schedule: stop("hold") }, /^Interrupted: asked/, "bad"], ["no rule fits", { profile, definitions: norule }, /^Failed: no rule/, "bad"], ["document refused", { profile, op: "pow" }, /cannot be run/, null], ["refused before the start", { profile, op: "add", grant: { W: 5 } }, /Refused before the start/, null]);
cases.push(["17 by 5", {}, /^Result: ⟨3,2⟩/, "good"], ["17 by 0", { y: 0 }, /^Result: ⟨0,17⟩/, "good"], ["certified stop", { op: "shl", x: 1, y: 10n ** 30n }, /^Stopped: not enough work\. This step needs more than the 297 left/, "bad"],
  ["too long an answer", { op: "shl", x: 1, y: 1000000, grant: { W: 10n ** 9n, C: 10n ** 9n } }, /^Not finished: .*Paid so far/s, "unfinished"], ["price of over a million digits", { op: "shl", x: 1, y: (1n << 1000004n) - 1n, grant: { W: 1n << 1000003n, C: 5 } }, /^Stopped: not enough work/, "bad"],
  ["without end", { definitions: endless, grant: { W: 10n ** 9n, C: 5 } }, /^Not finished: .*at most 1,000,000 steps.*Paid so far/s, "unfinished"]);
(async () => {
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 2 }); const errors = [], asked = new Set();
  page.on("pageerror", (e) => errors.push(e.message)); page.on("request", (r) => asked.add(path.basename(r.url())));
  await page.goto("file://" + path.resolve(folder, "index.html"));
  console.log("Chromium " + browser.version());
  for (const [name, d, want, colour] of cases) {
    await page.locator("#editor").evaluate((e) => (e.open = true)); await page.locator("#document").evaluate((e, v) => (e.value = v), doc(d)); await page.click("#load");
    let longest = 0;
    for (let i = 0; i < 30 && await page.locator("#run").isVisible() && await page.locator("#last").isEnabled(); i++) { const t = Date.now(); await page.click("#last"); await page.evaluate(() => 0); longest = Math.max(longest, Date.now() - t); }
    const run = await page.locator("#run").isVisible(), box = run ? "#outcome" : "#problem", said = (await page.locator(box).innerText()).trim(), cls = run ? await page.locator(box).getAttribute("class") : null;
    const ok = want.test(said) && cls === colour; if (!ok) bad++;
    console.log(`${ok ? "=" : "x"} ${(d.profile ?? "a4-pair")} ${name}: ${said.replace(/\s+/g, " ").slice(0, 170)} [${cls ?? "refused"}; ${run ? await page.locator("#position").innerText().then((t) => t.slice(0, 60)) : "-"}; longest press ${longest} ms]`);
    if (name === "17 by 5") { const t = await page.locator("#step").innerText(); console.log(t.split("\n").slice(4, 16).join(" | ")); await page.screenshot({ path: path.join(pictures, "divide.png"), fullPage: true }); }
    if (name === "without end") await page.locator("#outcome").screenshot({ path: path.join(pictures, "cut-off.png") });
  }
  for (const [name, d] of [["mul", { op: "mul" }], ["shl", { op: "shl", y: 3 }], ["and", { op: "and" }], ["short", { x: 5, y: 17 }], ["mul of a wrong kind", { op: "mul", pool: { x: ["tuple", []], y: 5 } }]]) {
    await page.locator("#document").evaluate((e, v) => (e.value = v), doc(d)); await page.click("#load"); await page.click("#last");
    const t = (await page.locator("#step").innerText()).split("\n"), at = t.indexOf("Working space"); console.log(`  ${name}: ${t.find((l) => l.includes(" = ") && l.includes("both numbers")) ?? ""} | ${at < 0 ? "no line on working space" : t[at + 1]}`);
  }
  await page.setViewportSize({ width: 360, height: 740 });
  await page.locator("#document").evaluate((e, v) => (e.value = v), doc({})); await page.click("#load"); await page.click("#last");
  const over = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth); if (over > 0) bad++;
  console.log(`${over > 0 ? "x" : "="} 360 pixels wide: ${over} pixels stick out`); await page.screenshot({ path: path.join(pictures, "narrow.png"), fullPage: true });
  if (errors.length) bad++; console.log(`script errors: ${errors.length} ${errors.join("; ")}; files asked for: ${[...asked].sort().join(", ")}`);
  await browser.close(); console.log(bad ? `${bad} wrong` : "all as wanted"); process.exit(bad ? 1 : 0);
})();
