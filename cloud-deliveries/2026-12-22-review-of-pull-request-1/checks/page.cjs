/* The reviewer's own check of the main page findings, in Chromium through Playwright, offline.
 * Usage: node page.cjs FOLDER_WITH_INDEX_HTML . Prints one line per point: ok or PROBLEM. */
"use strict";
const { chromium } = require("playwright"), fs = require("node:fs"), path = require("node:path");
const doc = (change = () => {}) => { const d = { batch: "B", start: "S", context: { admission: "A0", admission_map: "M0", build: "B0", descriptors: { canonical: "K0", hash: "H0", profile: "a3b-pair" }, export: "b", program: "P", schedule: "no-external-interruption", scope: "serial-root" },
  pool: { n: 1234, one: 1 }, admissions: { h: "n" }, offered: ["h"], grant: { W: 100, C: 100 }, declarations: [["ch", 2]], program: { entry: "d", definitions: { d: { parameters: ["p"], root: "r", sites: { r: ["local", "d.p"] } } } }, selection: ["d", "r", 1], builtin_pool: [] }; change(d, d.program.definitions); return JSON.stringify(d); };
(async () => {
  const browser = await chromium.launch({ args: ["--no-sandbox"] }), url = "file://" + path.resolve(process.argv[2], "index.html");
  const requests = [], errors = [];
  const open = async () => { const p = await browser.newPage(); p.on("request", (r) => requests.push(r.url())); p.on("pageerror", (e) => errors.push(e.message)); await p.goto(url); await p.evaluate(() => { document.getElementById("editor").open = true; }); return p; };
  const run = async (p, text) => { await p.fill("#document", text); await p.click("#load"); };
  const position = (p) => p.textContent("#position"), say = (good, name, seen) => console.log(`${good ? "ok     " : "PROBLEM"} ${name}: ${seen}`);
  const p = await open();
  { const bad = '<img src=x onerror="window.pwn=1"><script>window.pwn=1</script>'.replaceAll('"', "'");
    await run(p, doc((d) => { d.declarations = [["<img src=x onerror='window.pwn=1'>".replace(/[(),.]/g, ""), 2]]; d.batch = bad; d.context.build = bad; d.pool[bad] = 77; const s = d.program.definitions; s[bad.replaceAll(".", "")] = { parameters: [bad.replaceAll(".", "") + "p"], root: "a", sites: { a: ["literal", bad] } }; d.context.schedule = { selection: ["d", "r", 1], after: "commit", cause: bad }; }));
    await p.click("#last"); say(!(await p.evaluate(() => window.pwn || document.querySelectorAll("img,main script").length)), "markup in names", (await p.textContent("#outcome")).slice(0, 60)); }
  { await run(p, doc((d, q) => { d.declarations = [["c\u202e", 1]]; q.d.sites = { r: ["case", "c\u202e", 0, "a"], a: ["local", "d.p"] }; })); await p.click("#last");
    const seen = await p.evaluate(() => { // the digits of 1234 from left to right as they are drawn
      const walk = document.createTreeWalker(document.getElementById("outcome"), NodeFilter.SHOW_TEXT), found = []; for (let n; (n = walk.nextNode());) for (let i = 0; i < n.data.length; i++) if (/[1-4]/.test(n.data[i]) && n.parentElement.className === "code") { const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1); found.push([r.getBoundingClientRect().left, n.data[i]]); }
      return found.sort((a, b) => a[0] - b[0]).map((x) => x[1]).join(""); });
    say(/1234/.test(seen), "U+202E in a choice name, 1234 is drawn as", seen); }
  { await p.selectOption("#example", { index: 9 }); for (let i = 0; i < 6; i++) await p.click("#forward"); await p.check("#linked"); await run(p, doc((d) => { d.selection = ["d", "zz", 1]; })); await p.uncheck("#linked");
    say(/Before/.test(await position(p)), "a new document starts at its beginning", await position(p)); }
  { await p.selectOption("#example", { index: 4 }); await p.focus("#example"); await p.keyboard.press("ArrowRight"); const at = await p.evaluate(() => document.getElementById("example").selectedIndex), pos = await position(p);
    say(at !== 4 || /Before/.test(pos), "arrow in the example list does not step", `example ${at + 1}, ${pos}`); }
  { await p.selectOption("#example", { index: 0 }); await p.focus("#forward"); for (let i = 0; i < 3; i++) await p.keyboard.press("Enter"); await p.waitForTimeout(200); const tag = await p.evaluate(() => document.activeElement.id || document.activeElement.tagName); say(tag !== "BODY", "focus after the last step", tag); }
  { const bytes = Buffer.from(doc((d) => { d.batch = "@@"; })); bytes[bytes.indexOf("@@")] = 0xff; await p.setInputFiles("#file", { name: "x.json", mimeType: "application/json", buffer: bytes }); await p.waitForFunction(() => /UTF-8/.test(document.getElementById("problem").textContent));
    await p.click("#load"); say(await p.isVisible("#problem"), "a file that is not UTF-8 stays refused after Run this document", (await p.isVisible("#problem")) ? "refused" : "it runs"); }
  { const loop = (main, w) => doc((d, q) => { d.grant = { W: "@W", C: "@W" }; q.d.sites = main; }).replaceAll('"@W"', w);
    await run(p, loop({ r: ["call", "d", ["x"]], x: ["local", "d.p"] }, "250001")); const presses = []; for (let i = 0; i < 6 && !/ of /.test(await position(p)); i++) { await p.click("#last"); }
    await p.click("#first"); await p.click("#last"); presses.push(await position(p)); say(/250002 of 250002/.test(presses[0]), "To the end on a run that is already complete", presses[0]);
    const text = loop({ r: ["call", "d", ["x"]], x: ["prim", "add", ["a", "b"]], a: ["local", "d.p"], b: ["local", "d.p"] }, "9".repeat(60)); await run(p, text); const times = [];
    for (let i = 0; i < 3; i++) { const t = Date.now(); await p.click("#last", { timeout: 60000 }); times.push(Date.now() - t); } say(Math.max(...times) < 3000, `doubling for ever, ${text.length} bytes, three times To the end`, times.join(", ") + " ms"); }
  say(errors.length === 0, "exceptions", errors.length); say(new Set(requests).size === 5 && requests.length === 5, "requests", [...new Set(requests)].map((u) => path.basename(u)).join(" "));
  await browser.close();
})();
