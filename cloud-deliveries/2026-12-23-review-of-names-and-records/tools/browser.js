// Opens the page from disk without a window, steps all examples, and compares the names shown with loom.js itself.
const { chromium } = require('playwright'); const [,, dir, shot] = process.argv;
(async () => {
  const b = await chromium.launch(); const page = await b.newPage({ deviceScaleFactor: 2, viewport: { width: 1300, height: 1000 } });
  const errors = [], requests = []; page.on('pageerror', e => errors.push(String(e))); page.on('console', m => m.type() === 'error' && errors.push(m.text())); page.on('request', r => requests.push(r.url().split('/').pop()));
  await page.goto('file://' + dir + '/index.html');
  const Loom = require(dir + '/loom.js'), examples = require(dir + '/examples.js');
  let steps = 0, shownNew = 0, shownUse = 0, bad = [];
  for (const e of examples) {
    await page.selectOption('#example', { index: examples.indexOf(e) }); await page.evaluate(() => document.activeElement.blur());
    let run; try { run = Loom.admit(Loom.readStart(e.document)).run; } catch {}
    if (!run) continue; while (run.next());
    // to the first step
    for (let i = 0; i < run.events.length + 2; i++) await page.keyboard.press('ArrowLeft');
    let seen = 0;
    for (let i = 0; i <= run.events.length; i++) {
      const text = await page.evaluate(() => document.querySelector('main')?.innerText ?? document.body.innerText);
      const m = [...text.matchAll(/\((new|uses) value (\d+)\)/g)].map(x => x[0]);
      const w = run.events[i - 1]; // step 0 may be "before the first step"
      seen = Math.max(seen, 0); if (m.length) { m[0].startsWith('(new') ? shownNew++ : shownUse++; }
      if (w) { steps++; const n = w.value && run.name(w.value); const want = w.formation ? `(new value ${w.formation[1]})` : Array.isArray(n) && n[0] === 'formed' ? `(uses value ${n[1]})` : undefined;
        if ((m[0] ?? undefined) !== want) bad.push([e.id, i, m[0], want]); }
      if (e.id === 'same-value' && i === run.events.length && shot) await page.screenshot({ path: shot });
      await page.keyboard.press('ArrowRight');
    }
  }
  // Labels
  const doc = JSON.parse(examples.find(e => e.id === 'same-value').document); doc.context.descriptors.canonical = 'K1';
  await page.evaluate((t) => { document.querySelector('#editor').open = true; document.querySelector('#document').value = t; document.querySelector('#load').click(); }, JSON.stringify(doc));
  await page.waitForTimeout(100);
  const all = await page.evaluate(() => document.body.innerText); console.log('label K1:', (all.match(/.*descriptors canonical.*/) ?? ['accepted'])[0]);
  console.log(JSON.stringify({ steps, shownNew, shownUse, mismatches: bad.length, first: bad.slice(0, 4), errors, requests: [...new Set(requests)] })); await b.close();
})();
