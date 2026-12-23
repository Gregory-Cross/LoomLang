// The playground and the pages in Chromium. usage: NODE_PATH=... node browser.cjs CLONE [--plant]
// Pages are drawn by pandoc (GitHub's Markdown), so not by GitHub itself. --plant: one wrong expected result, one wrong heading link.
const {chromium} = require('playwright'), fs = require('fs'), path = require('path'), cp = require('child_process');
const R = path.resolve(process.argv[2]), plant = process.argv.includes('--plant'); let good = 0; const bad = [];
const ok = (c, what) => { c ? good++ : bad.push(what); };
(async () => {
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1200, height: 900}}), asked = new Set(), errs = [];
  p.on('request', r => asked.add(r.url())); p.on('pageerror', e => errs.push(String(e))); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  console.log('Chromium', b.version());
  await p.goto('file://' + R + '/playground/index.html');
  const out = async () => (await p.innerText('#outcome')).replace(/\s+/g, ' ');
  const example = async s => { const t = (await p.$$eval('#example option', o => o.map(x => x.textContent))).find(x => x.startsWith(s)); await p.selectOption('#example', {label: t}); let n = 0; while (await p.isEnabled('#forward')) { await p.click('#forward'); if (++n > 200) break; } return n; };
  let n = await example('2. Adding two numbers'), t = await out(); console.log('example 2:', n, 'steps |', t);
  ok(n === 4 && t.includes('Result: 7') && t.includes(plant ? '37 work' : '36 work and 3 construction'), 'example 2: ' + t);
  n = await example('3. Running out of work'); t = await out(); console.log('example 3:', n, 'steps |', t); ok(t.startsWith('Stopped: not enough work'), 'example 3: ' + t);
  const total = await p.$$eval('#example option', o => o.length);
  for (let i = 1; i <= total; i++) { await example(i + '. '); const o = await out(), q = await p.isVisible('#problem') ? (await p.innerText('#problem')) : ''; ok(o || q, 'example ' + i + ' ends without a word'); }
  console.log('examples stepped to their end:', total);
  const label = await p.innerText('#editor summary'); ok(label.includes('Start document (JSON)'), 'label ' + label);
  await p.evaluate(() => { document.getElementById('editor').open = true; });
  ok(await p.isVisible('text=Open a file'), 'Open a file'); ok(await p.isVisible('text=To the end'), 'To the end'); ok(await p.isVisible('text=Forward'), 'Forward');
  const rd = f => fs.readFileSync(R + '/docs/start/' + f, 'utf8');
  const open = async (name, text, want) => { await p.setInputFiles('#file', {name, mimeType: 'application/json', buffer: Buffer.from(text)}); await p.waitForTimeout(300); if (await p.isEnabled('#last')) await p.click('#last'); await p.waitForTimeout(1500); const o = (await out()) + (await p.isVisible('#problem') ? await p.innerText('#problem') : ''); console.log(name, '|', o.slice(0, 200)); ok(want.every(w => o.includes(w)), name + ': ' + o); };
  await open('first.json', rd('first.json'), ['Result: 7', '36 work and 3 construction']);
  await open('times.json', rd('times.json'), ['Result: 42', '639 work and 55 construction']);
  await open('no-solution.json', rd('no-solution.json'), ['contradiction.0(⟨⟩)', '6682 work and 455 construction']);
  await open('changed certificate', rd('no-solution.json').replace('"multipliers": ["tuple", ["+1", "-2", "+1"]]', '"multipliers": ["tuple", ["+1", "-2", "+2"]]'), ['truth.0(⟨⟩)']);
  await open('unmatched.json', rd('unmatched.json'), ['3 work and 0 construction']);
  await open('interrupted.json', rd('interrupted.json'), ['36 work and 3 construction']);
  const x = rd('first.json').replace('"five": 5,', '"five": 5, "twelve": 12,').replace('{"input": "five"}', '{"input": "twelve"}');
  await open('twelve', x, ['Stopped', '41']); await open('twelve, 44', x.replace('"W": 40', '"W": 44'), ['Result: 14']);
  const outside = [...asked].filter(u => !u.startsWith('file:') && !u.startsWith('data:')); ok(!outside.length, outside); console.log('requests outside the disk:', outside.length, '| files read:', asked.size, '| errors:', errs.length); ok(!errs.length, errs);
  // the pages, drawn
  const pages = ['README.md', ...fs.readdirSync(R + '/docs/start').filter(f => f.endsWith('.md')).map(f => 'docs/start/' + f), 'docs/about/HOW-IT-WAS-BUILT.md', 'docs/about/WHERE-TO-PICK-UP.md', 'docs/about/DESIGN-EXPLAINED.md', 'reference/ocaml/README.md'];
  const ids = {}, html = f => cp.execFileSync('pandoc', ['-f', 'gfm', '-t', 'html', f], {maxBuffer: 1e8}).toString();
  const idsOf = async f => { if (!ids[f]) { const q = await b.newPage(); await q.setContent(html(f)); ids[f] = new Set(await q.$$eval('[id]', e => e.map(x => x.id))); await q.close(); } return ids[f]; };
  let links = 0; const shots = process.env.SHOTS;
  for (const f of pages) {
    let h = html(R + '/' + f); if (plant && f === 'README.md') h += '<a href="docs/start/RUN.md#nowhere">x</a>';
    await p.setContent('<style>body{font:16px sans-serif;max-width:900px;margin:20px auto}td,th{border:1px solid #ccc;padding:5px}table{border-collapse:collapse}pre{overflow:auto;background:#f4f4f4;padding:8px}</style>' + h);
    for (const u of await p.$$eval('a[href]', a => a.map(x => x.getAttribute('href')))) { if (/^https?:/.test(u)) continue; links++; const [a, k] = u.split('#'), q = a ? path.resolve(path.dirname(R + '/' + f), a) : R + '/' + f; ok(fs.existsSync(q), f + ' -> ' + u); if (k && fs.existsSync(q)) ok((await idsOf(q)).has(k), f + ' -> ' + u); }
    const left = await p.evaluate(() => { const c = document.body.cloneNode(true); c.querySelectorAll('code,pre').forEach(e => e.remove()); return c.textContent; });
    if (f === 'README.md' || f.startsWith('docs/start')) { ok(!/\|---|```|\*\*|\]\(/.test(left), f + ': Markdown left over in the drawn page'); if (shots) await p.screenshot({path: shots + '/' + path.basename(f) + '.png', fullPage: true}); }
  }
  console.log('drawn pages:', pages.length, '| links followed in them:', links); console.log(good, 'as expected,', bad.length, 'not'); bad.slice(0, 8).forEach(x => console.log('NOT:', x)); await b.close(); process.exit(bad.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
