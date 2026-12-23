// Follow the browser way of README and RUN.md. usage: node browser.cjs TREE ; needs Playwright with Chromium
const {chromium} = require('playwright'), fs = require('fs'), T = process.argv[2];
(async () => {
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1100, height: 900}}), asked = new Set();
  p.on('request', r => asked.add(r.url().replace(/.*playground\//, ''))); p.on('pageerror', e => console.log('PAGE ERROR', e.message));
  await p.goto('file://' + T + '/playground/index.html');
  const out = async () => (await p.innerText('#outcome').catch(() => '')).replace(/\s+/g, ' ').trim(), prob = () => p.innerText('#problem').catch(() => '');
  const names = await p.$$eval('#example option', o => o.map(x => x.textContent));
  for (const want of ['2.', '3.']) {
    await p.selectOption('#example', {label: names.find(n => n.startsWith(want))}); let n = 0;
    while (await p.isEnabled('#forward') && n < 100) { await p.click('#forward'); n++; }
    console.log(names.find(n => n.startsWith(want)), '| forward', n, '|', await out(), '|', (await p.innerText('#allowances')).replace(/\s+/g, ' '));
    if (want === '2.') console.log((await p.innerText('#program')).slice(0, 200));
  }
  const open = async (name, text) => { await p.setInputFiles('#file', {name, mimeType: 'application/json', buffer: Buffer.from(text)}); await p.waitForTimeout(300);
    if (await p.isEnabled('#last').catch(() => false)) await p.click('#last'); await p.waitForTimeout(1500); console.log(name, '|', (await out()).slice(0, 220), '|', (await prob()).slice(0, 300)); };
  if (!(await p.isVisible('text=Open a file'))) { console.log('"Open a file" is hidden until the details are opened'); await p.click('#editor summary'); }
  const d = f => fs.readFileSync(T + '/docs/start/' + f, 'utf8');
  await open('first.json', d('first.json')); await open('times.json', d('times.json')); await open('no-solution.json', d('no-solution.json'));
  await open('changed certificate', d('no-solution.json').replace('"multipliers": ["tuple", ["+1", "-2", "+1"]]', '"multipliers": ["tuple", ["+1", "-2", "+2"]]'));
  await open('own slip', d('first.json').replace('main.x', 'x'));
  console.log('asked for:', [...asked].join(' ')); await b.close();
})();
