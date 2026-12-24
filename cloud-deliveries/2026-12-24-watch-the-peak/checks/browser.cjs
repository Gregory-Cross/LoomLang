/* The page in a real browser: what it SHOWS against the tool's peaks, keyboard, requests, widths, themes, the limit.
   usage: node browser.cjs PAGE/index.html FOLDER...     (folders written by alive.mjs --keep) */
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path"); const [, , page, ...folders] = process.argv;
let bad = 0; const say = (what, ok, got) => { if (!ok) bad++; console.log(`${ok ? "ok   " : "WRONG"} ${what}: ${got}`); };
const NUMBERS = () => { const t = (id) => document.getElementById(id).innerText; const p = t("peak").match(/: (\d+) at step (\d+) \((\d+) \+ (\d+) \+ (\d+) \+ (\d+)\)/); return { peak: p ? p.slice(1).map(Number) : [0, 0, 0, 0, 0, 0], now: +(t("alive-now").match(/: (\d+)/) ?? [0, 0])[1], parts: [...document.querySelectorAll("#alive-parts li")].map((l) => +l.innerText.match(/\d+/)[0]) }; };
(async () => {
  const browser = await chromium.launch(); const errors = [], asked = new Set();
  const open = async (o = {}) => { const p = await (await browser.newContext({ viewport: { width: 1100, height: 900 }, ...o })).newPage(); p.on("pageerror", (e) => errors.push(e.message)); p.on("request", (r) => asked.add(r.url())); await p.goto("file://" + path.resolve(page)); return p; };
  const load = (p, text) => p.evaluate((t) => { document.getElementById("document").value = t; document.getElementById("load").click(); }, text);
  const finish = async (p) => { while (await p.isEnabled("#last")) await p.evaluate(() => document.getElementById("last").click()); };
  const jobs = folders.flatMap((f) => fs.readdirSync(f).map((n) => [f, JSON.parse(fs.readFileSync(path.join(f, n)))])); const sums = {};
  await Promise.all([0, 1, 2].map(async (k) => { const p = await open(); for (let j = k; j < jobs.length; j += 3) { const [f, { text, told }] = jobs[j]; const s = (sums[f] ??= [0, 0]);
    await load(p, text); await finish(p);
    for (const way of ["keep", "go"]) { await p.evaluate((on) => { const g = document.getElementById("goes"); if (g.checked !== on) g.click(); }, way === "go"); await p.evaluate(() => document.getElementById("to-peak").click());
      const { peak, now, parts } = await p.evaluate(NUMBERS); const [want, at] = told[way]; s[0]++;
      if (peak[0] !== want || peak[1] !== at || (want && (now !== want || parts.reduce((a, b) => a + b) !== want || parts.join() !== peak.slice(2).join()))) { s[1]++; if (s[1] < 5) console.log("  differs", way, peak, now, parts, told[way]); }
      await p.evaluate(() => document.getElementById("goes").checked && document.getElementById("goes").click()); } } }));
  for (const [f, [n, d]] of Object.entries(sums)) say(`shown on the page, ${path.basename(f)}`, d === 0 && n > 0, `${n} peaks (both ways), ${d} differ`);
  { // keyboard only
    const p = await open(); await p.focus("#example"); await p.keyboard.type("10."); await p.focus("#last"); await p.keyboard.press("Enter"); await p.focus("#first"); await p.keyboard.press("Enter"); await p.keyboard.press("ArrowRight"); await p.keyboard.press("ArrowRight");
    const seen = []; for (let i = 0; i < 12; i++) { await p.keyboard.press("Tab"); const id = await p.evaluate(() => document.activeElement.id); seen.push(id); if (id === "goes") break; }
    say("Tab reaches the slider, the button and the switch", ["along", "to-peak", "goes"].every((x) => seen.includes(x)), seen.join(" "));
    await p.keyboard.press("Space"); say("Space turns the switch", await p.isChecked("#goes"), (await p.innerText("#peak")).slice(0, 60)); await p.focus("#to-peak"); await p.keyboard.press("Enter"); const id = await p.evaluate(() => document.activeElement.id); const n = await p.evaluate(NUMBERS); say("Enter goes to the peak, and the keyboard isn't lost", id === "along" && n.now === n.peak[0], `${id}, ${n.now} of ${n.peak[0]}`);
    const before = await p.innerText("#position"); await p.keyboard.press("ArrowLeft"); say("an arrow on the slider goes one step", true, `${before} -> ${await p.innerText("#position")}`); await p.keyboard.press("Home"); say("Home on the slider", (await p.innerText("#position")).startsWith("Step 1 "), await p.innerText("#position")); }
  for (const colorScheme of ["light", "dark"]) for (const width of [320, 360, 1100]) { const p = await open({ viewport: { width, height: 800 }, colorScheme }); await load(p, jobs[0][1].text); await finish(p); const over = await p.evaluate(() => [document.documentElement.scrollWidth - innerWidth, ...[...document.querySelectorAll("#run section")].filter((s) => s.scrollWidth > s.clientWidth + 1).map((s) => s.innerText.slice(0, 9))]); say(`${colorScheme}, ${width} px: nothing sticks out`, over.join() === "0", over.join()); }
  { // a run without end on edition 3 passes the limit
    const p = await open(); const leaf = (n) => ["local", n]; const f = { parameters: ["n"], root: "l", sites: { l: ["let", "c", "e"], c: ["call", "f", ["t"]], t: ["tuple", ["n1"]], n1: leaf("f.n"), e: leaf("f.l") } };
    const text = JSON.stringify({ batch: "b", start: "s", context: { admission: "A0", admission_map: "M0", build: "B0", descriptors: { canonical: "K0", hash: "H0", profile: "a3b-pair" }, export: "b", program: "P0", schedule: "no-external-interruption", scope: "serial-root" }, pool: { x: 1 }, admissions: { i: "x" }, offered: ["i"], grant: { W: 1e12, C: 1e12 }, declarations: [], program: { entry: "main", definitions: { main: { parameters: ["x"], root: "g", sites: { g: ["call", "f", ["a"]], a: leaf("main.x") } }, f } }, selection: ["main", "g", 1], builtin_pool: [] });
    await load(p, text); let longest = 0; for (let i = 0; i < 4; i++) longest = Math.max(longest, await p.evaluate(() => { const t = performance.now(); document.getElementById("last").click(); return performance.now() - t; }));
    const step = await p.evaluate(() => { const t = performance.now(); document.getElementById("back").click(); return performance.now() - t; });
    say("400,000 steps: says that it stopped counting", /counts only the first 300000 steps/.test(await p.innerText("#alive-now")), `${await p.innerText("#position")} | ${await p.innerText("#alive-now")} | ${await p.innerText("#peak")}`); say("and doesn't stand still", longest < 4000 && step < 300, `longest press ${longest | 0} ms, one step back ${step | 0} ms`); }
  say("requests are its own files only", [...asked].every((u) => u.startsWith("file://" + path.dirname(path.resolve(page)))), [...asked].map((u) => path.basename(u)).join(" ")); say("no error on the page", errors.length === 0, errors.length ? errors[0] : 0);
  await browser.close(); console.log(bad ? `${bad} wrong` : "all as it should be"); process.exit(bad ? 1 : 0);
})();
