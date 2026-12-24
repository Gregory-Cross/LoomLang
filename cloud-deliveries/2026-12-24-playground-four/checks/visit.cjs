// node visit.cjs PLAYGROUND PICTURES PREFIX   In Chromium, as a visitor: opens the page from the disk, takes the list, presses the buttons, looks.
"use strict";
const path = require("node:path"), { chromium } = require("playwright");
const [folder, pictures, prefix] = process.argv.slice(2);
(async () => {
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: 1100, height: 1000 }, deviceScaleFactor: 2 });
  const errors = [], asked = [];
  page.on("pageerror", (e) => errors.push(e.message)); page.on("console", (m) => m.type() === "error" && errors.push(m.text())); page.on("request", (r) => asked.push(path.basename(r.url())));
  await page.goto("file://" + path.resolve(folder, "index.html"));
  const text = async (id) => (await page.locator(id).isVisible()) ? (await page.locator(id).innerText()).replace(/\n+/g, " | ") : "(hidden)";
  const say = async (what) => console.log(`${what}\n  edition: ${await text("#edition")}\n  position: ${await text("#position")}\n  outcome: ${(await text("#outcome")).slice(0, 400)}\n  problem: ${await text("#problem")}`);
  const shoot = (n) => page.screenshot({ path: path.join(pictures, `${prefix}-${n}.png`), fullPage: true });
  await say("The page as it opens");
  const titles = await page.locator("#example option").allTextContents(); console.log(`examples: ${titles.length}`);
  await page.selectOption("#example", { index: 1 }); await page.click("#last"); await say(titles[1]); await shoot("edition-3");
  const four = titles.map((t, i) => [t, i]).filter(([t]) => /edition 4/i.test(t));
  for (const [t, i] of four) { await page.selectOption("#example", { index: i }); await page.click("#last"); await say(t); console.log(`  step: ${await text("#step")}`); }
  await page.selectOption("#example", { index: four[0][1] }); await page.click("#last"); await shoot("edition-4");
  // The keys, back and forward
  await page.keyboard.press("ArrowLeft"); console.log(`left arrow: ${await text("#position")}, outcome ${await text("#outcome")}`); await page.keyboard.press("ArrowRight"); console.log(`right arrow: ${await text("#position")}`);
  // 17 -> 23, by typing into the document
  await page.click("#editor summary"); const doc = await page.inputValue("#document");
  const put = async (what, d) => { await page.fill("#document", d); await page.click("#load"); if (await page.locator("#run").isVisible() && await page.locator("#last").isEnabled()) await page.click("#last"); await say(what); };
  await put("17 made 23", doc.replace(/\b17\b/, "23"));
  await put("divided by 0", doc.replace(/("divisor": ?)5/, "$10")); console.log(`  step: ${await text("#step")}`);
  await put("too little work", doc.replace(/("W": ?)\d+/, "$150")); console.log(`  step: ${await text("#step")}`);
  await put("divmod under edition 3", doc.replace("a4-pair", "a3b-pair")); await page.click("#editor summary"); await shoot("wrong-document"); await page.click("#editor summary");
  await put("a comma too many", doc.replace("{", "{,"));
  await put("a wrong word for the profile", doc.replace("a4-pair", "a4"));
  await put("divmod written with three operands", doc.replace(/(\["prim", ?"divmod", ?\[)/, '$1"left",'));
  await put("a member that doesn't belong", doc.replace('"grant"', '"grants"'));
  await put("a certified stop: 17 shifted left by 2^70", doc.replace('"divmod",', '"shl",').replace(/("divisor": ?)5/, `$1${2n ** 70n}`)); console.log(`  step: ${await text("#step")}`); console.log(`  last row of the log: ${(await page.locator("#log tbody tr").last().innerText()).replace(/\s+/g, " ")}`);
  await page.click("#editor summary"); await shoot("certified");
  console.log(`errors: ${errors.length ? errors.join("; ") : "none"}\nfiles asked for: ${[...new Set(asked)].join(", ")}`);
  // A telephone: does anything stick out?
  await page.setViewportSize({ width: 390, height: 800 }); await page.selectOption("#example", { index: four[0][1] }); await page.click("#last");
  console.log(`at 390 wide the page needs ${await page.evaluate(() => document.documentElement.scrollWidth)}`);
  await browser.close();
})();
