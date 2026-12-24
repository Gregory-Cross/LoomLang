// visit.cjs PLAYGROUND-FOLDER PICTURES: a visitor types a program, runs it, sees the price beside the lines. Exit 1 if anything is not as said.
const { chromium } = require("playwright"); const path = require("path");
(async () => {
  const [folder, pics] = process.argv.slice(2); const b = await chromium.launch();
  const page = await b.newPage({ viewport: { width: 1100, height: 900 }, deviceScaleFactor: 2 }); const errors = []; let bad = 0;
  page.on("pageerror", (e) => errors.push(e.message)); page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
  const say = (what, ok, more = "") => { bad += !ok; console.log(ok ? "ok " : "BAD", what, more); };
  await page.goto("file://" + path.resolve(folder, "index.html"));
  say("an example has no lines box", await page.isHidden("#lines-box"));
  await page.click("#writer summary"); await page.click("#run-text"); say("the text runs", await page.isVisible("#run") && await page.isVisible("#lines-box"));
  await page.click("#last"); const out = await page.innerText("#outcome"); if (errors.length) console.log(errors); say("sum to 10", /Result: 55/.test(out), out.replace(/\s+/g, " "));
  const sums = await page.$$eval("#lines tbody tr", (r) => r.map((x) => [...x.cells].slice(0, 3).map((c) => +c.textContent)).reduce((a, x) => a.map((y, i) => y + x[i])));
  const paid = out.match(/Paid in all: (\d+) work and (\d+)/).slice(1).map(Number); say("the lines add up to what was paid", sums[0] === paid[0] && sums[1] === paid[1], sums.join(" "));
  await page.screenshot({ path: path.join(pics, "text-run.png"), fullPage: false }); await page.locator("#lines-box").screenshot({ path: path.join(pics, "lines.png") });
  await page.click("#back"); await page.click("#back"); await page.click("#first");
  say("back at the start nothing is paid", (await page.$$eval("#lines td.n:first-child", (c) => c.map((x) => x.textContent).join(""))) === "");
  await page.fill("#text", "main(x) =\n  if x > 1 then 3\n\ninput 5\ngrant 100 10\n"); await page.click("#run-text");
  const p = await page.innerText("#problem"); say("a wrong text names its line", /Line 2/.test(p) && await page.isHidden("#run"), p.replace(/\s+/g, " "));
  await page.locator("#problem").screenshot({ path: path.join(pics, "wrong.png") });
  await page.fill("#text", "main(x) = x\n"); await page.click("#run-text"); say("no input: said so", /input/.test(await page.innerText("#problem")), (await page.innerText("#problem")).replace(/\s+/g, " "));
  await page.fill("#text", "edition 4\nmain(x) =\n  let q = divmod(x, 7)\n  <q[0], q[1], x*x>\ninput 1000000000000000000000000\ngrant 20000 2000\n"); await page.click("#run-text"); await page.click("#last");
  say("edition 4 and long numbers", (await page.innerText("#outcome")).includes(`⟨${10n ** 24n / 7n},${10n ** 24n % 7n},${10n ** 48n}⟩`));
  await page.selectOption("#example", { index: 1 }); say("an example again: the box goes", await page.isHidden("#lines-box") && await page.isVisible("#run"));
  say("no error in the console", errors.length === 0, errors.join("; ")); await b.close(); process.exit(bad ? 1 : 0);
})();
