// The page itself, read back in Chromium: node page.cjs PLAYGROUND/index.html ROWS.cjs FOLDER_OF_STARTS [wide|narrow|long]
const { chromium } = require("playwright"), { execFileSync } = require("node:child_process"), { join, dirname } = require("node:path");
const [, , page, rowsTool, folder, only] = process.argv; let wrong = 0;
const say = (ok, words) => { if (!ok) wrong++; console.log((ok ? "ok     " : "WRONG  ") + words); };
const rows = (f) => JSON.parse(execFileSync("node", [rowsTool, dirname(page), f], { maxBuffer: 2 ** 30 }));
(async () => {
  const browser = await chromium.launch();
  for (const [name, width, colorScheme] of [["wide", 1200, "light"], ["narrow", 320, "dark"], ["long", 1000, "light"]]) {
    if (only && only !== name) continue;
    const context = await browser.newContext({ viewport: { width, height: 800 }, colorScheme }); const p = await context.newPage();
    const asked = [], errors = []; p.on("request", (r) => asked.push(r.url())); p.on("pageerror", (e) => errors.push(e.message));
    await p.goto("file://" + page);
    const text = (id) => p.textContent("#" + id); const open = (f) => p.setInputFiles("#file", join(folder, f));
    const number = async () => Number((await text("alive-now")).match(/: (\d+)/)?.[1]);
    if (name === "long") {
      await open("long.json"); let presses = 0, t = Date.now(), slowest = 0;
      while (!(await p.isDisabled("#last")) && presses < 80) { const a = Date.now(); await p.click("#last"); slowest = Math.max(slowest, Date.now() - a); presses++; }
      say(/of|Step/.test(await text("position")), `long run: ${(await text("position")).trim()}; ${presses} presses, ${Date.now() - t} ms, the slowest press ${slowest} ms`);
      say(/was not counted\. This page counts only the first 300000 steps/.test(await text("alive-now")), `after the limit: ${await text("alive-now")}`);
      say(/^Peak so far/.test(await text("peak")), `the peak: ${await text("peak")}`);
      await p.click("#to-peak"); say(/, the peak/.test(await text("alive-now")), `the button still leads to it: ${await text("alive-now")}`);
      say(/This page counts only the first/.test(await text("peak")), `there the page says that later steps are missing: ${await text("peak")}`);
    } else {
      for (const f of name === "wide" ? ["short.json", "thin.json"] : ["short.json"]) {
        const want = rows(join(folder, f)); await open(f); await p.click("#last");
        for (const way of ["stays", "goes"]) {
          await p.setChecked("#goes", way === "goes");
          say(new RegExp(`^Peak[^:]*: ${want[way].peak[0]} at step ${want[way].peak[1]} `).test(await text("peak")), `${f} ${way}: ${await text("peak")}`);
          const { most } = await p.evaluate(() => ({ most: Math.min(...[...document.querySelectorAll("#curve path")].flatMap((d) => [...d.getAttribute("d").matchAll(/V([\d.]+)/g)].map((m) => +m[1]))) }));
          say(most === 0, `${f} ${way}: the drawn curve reaches its full height (${most})`);
          const n = want[way].rows.length; let bad = 0;
          for (const at of [1, 2, 3, Math.floor(n / 2), n - 1, n]) { await p.locator("#along").fill(String(at)); if ((await number()) !== want[way].rows[at - 1].reduce((a, b) => a + b)) bad++; }
          say(bad === 0, `${f} ${way}: six steps by the slider, ${bad} other`);
        }
        await p.setChecked("#goes", false);
        if (f === "short.json") { await p.locator("#along").fill(String(want.stays.rows.length)); say(/stop/i.test(await text("peak")), `a stopped run: the peak says that the run was stopped: ${await text("peak")}`); }
      }
      await open("short.json"); await p.click("h1"); await p.keyboard.press("ArrowRight"); await p.keyboard.press("ArrowRight"); await p.keyboard.press("ArrowLeft");
      say(/^Step 1\b/.test((await text("position")).trim()), "arrow keys: 2 on, 1 back");
      await p.focus("#last"); const reached = []; await p.keyboard.press("Enter");
      for (let i = 0; i < 12; i++) { await p.keyboard.press("Tab"); reached.push(await p.evaluate(() => document.activeElement.id)); }
      say(["along", "to-peak", "goes"].every((x) => reached.includes(x)), `Tab reaches: ${reached.filter(Boolean).join(" ")}`);
      const before = await text("peak"); await p.focus("#goes"); await p.keyboard.press("Space"); say(await p.isChecked("#goes"), `Space ticks the box; the peak: ${await text("peak")}`); await p.keyboard.press("Space"); say((await text("peak")) === before, "Space again: as before");
      await p.focus("#to-peak"); await p.keyboard.press("Enter"); say(/, the peak/.test(await text("alive-now")), "Enter on the button goes to the peak");
      const step = await text("position"); await p.keyboard.press("ArrowLeft"); say((await text("position")) !== step, "and the arrows go on from there");
      say(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `nothing is wider than ${width} pixels`);
      const contrast = await p.evaluate(() => { const l = (c) => { const [r, g, b] = c.match(/[\d.]+/g).map((x) => { x /= 255; return x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * g + .0722 * b; }; const bg = l(getComputedStyle(document.querySelector("#alive-title").parentElement).backgroundColor); const r = (a, b) => (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
        return { text: r(l(getComputedStyle(document.querySelector("#axis")).color), bg), bands: [...document.querySelectorAll("#curve path")].map((x) => +r(l(getComputedStyle(x).fill), bg).toFixed(1)) }; });
      say(contrast.text >= 4.5, `${colorScheme}: small text against its ground ${contrast.text.toFixed(1)}; the four bands ${contrast.bands.join(", ")}`);
    }
    say(errors.length === 0 && asked.every((u) => u.startsWith("file:")), `${name}: no error, ${asked.length} files asked for, all its own`); await context.close();
  }
  await browser.close(); console.log(wrong ? `${wrong} wrong` : "all as it should be"); process.exit(wrong ? 1 : 0);
})();
