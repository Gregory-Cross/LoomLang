// README and RUN.md, "In the browser": the playground from the disk. usage: node pg.cjs CLONE
const { chromium } = require('/opt/node22/lib/node_modules/playwright'), C = process.argv[2], fs = require('fs');
(async () => {
  const b = await chromium.launch(), p = await b.newPage(); const net = []; p.on('request', r => { if (!r.url().startsWith('file:')) net.push(r.url()); }); p.on('pageerror', e => console.log('PAGE ERROR', e.message));
  await p.goto('file://' + C + '/playground/index.html'); const names = await p.$$eval('#example option', o => o.map(x => x.textContent)); console.log(names.length + ' examples; 2: ' + names[1] + '; 3: ' + names[2]);
  const end = async () => { let n = 0; while (!(await p.isDisabled('#forward')) && n < 500) { await p.click('#forward'); n++; } return n; };
  const say = async w => { const t = await p.innerText('body'); console.log(w, '|', t.split('\n').filter(l => /(result|stopped|spent|paid|left|refused|cost|ran out|contradiction|truth\.0|36|6682)/i.test(l)).slice(0, 12).join(' / ').slice(0, 900)); };
  for (const i of [1, 2]) { await p.selectOption('#example', { index: i }); const n = await end(); await say(`example ${i + 1}, ${n} presses of Forward`); }
  await p.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true));
  for (const f of ['first', 'no-solution']) { await p.setInputFiles('input[type=file]', C + `/docs/start/${f}.json`); await p.waitForTimeout(500); if (await p.isEnabled('#load')) await p.click('#load'); await p.click('#last'); await p.waitForTimeout(1500); await say(f + '.json, To the end'); }
  console.log('requests to the network: ' + net.length); await b.close();
})();
