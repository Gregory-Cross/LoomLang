// Render an SVG in Chromium and measure its text. usage: node look.js FILE.svg OUT_PREFIX [shots,comma,separated]
// Modes: desktop (img, 1240), phone (img 100% of 375), direct (opened itself at 375), grey, dark, protan (simulated).
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
(async () => {
  const [, , file, out, want = ''] = process.argv, svg = fs.readFileSync(file, 'utf8'), shots = want.split(',');
  const b = await chromium.launch();
  const uri = 'data:image/svg+xml;base64,' + Buffer.from(svg).toString('base64');
  const F = `<svg width="0" height="0"><filter id="p" color-interpolation-filters="linearRGB"><feColorMatrix values="0.152 1.053 -0.205 0 0 0.115 0.786 0.099 0 0 -0.004 -0.048 1.052 0 0 0 0 0 1 0"/></filter></svg>`;
  const modes = { desktop: [1240, '', {}], phone: [375, '', { isMobile: true, deviceScaleFactor: 2, hasTouch: true }], grey: [1240, 'filter:grayscale(1)', {}],
    protan: [1240, 'filter:url(#p)', {}], dark: [1240, '', { colorScheme: 'dark' }] };
  for (const [m, [w, css, opt]] of Object.entries(modes)) {
    if (!shots.includes(m)) continue;
    const p = await (await b.newContext({ viewport: { width: w, height: 760 }, ...opt })).newPage();
    await p.setContent(`<meta name=viewport content="width=device-width">${F}<body style="margin:0;background:${m == 'dark' ? '#111' : '#fff'}"><img src="${uri}" style="width:100%;display:block;${css}">`);
    await p.waitForTimeout(200); await p.screenshot({ path: `${out}.${m}.png`, fullPage: false }); }
  // measurement: opened inline at natural size
  const p = await (await b.newContext({ viewport: { width: 1240, height: 800 } })).newPage();
  await p.setContent('<body style="margin:0">' + svg);
  const r = await p.evaluate(() => {
    const s = document.querySelector('svg'), W = s.viewBox.baseVal.width, H = s.viewBox.baseVal.height;
    const T = [...s.querySelectorAll('text')].map(t => { const q = t.getBBox(); return { x: q.x, y: q.y, r: q.x + q.width, b: q.y + q.height, f: parseFloat(getComputedStyle(t).fontSize), s: t.textContent }; });
    const over = T.filter(t => t.r > W || t.b > H || t.x < 0 || t.y < 0); let hit = [];
    for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) {
      const a = T[i], c = T[j], dx = Math.min(a.r, c.r) - Math.max(a.x, c.x), dy = Math.min(a.b, c.b) - Math.max(a.y, c.y);
      if (dx > 1 && dy > 0.35 * Math.min(a.f, c.f)) hit.push([a.s.slice(0, 40), c.s.slice(0, 40)]); }
    const fs = T.map(t => t.f); return { W, H, texts: T.length, min: Math.min(...fs), max: Math.max(...fs), clipped: over.map(t => [Math.round(t.r), t.s.slice(0, 60)]), overlaps: hit.slice(0, 4), noverlaps: hit.length }; });
  console.log(path.basename(file), JSON.stringify({ ...r, phoneMinPx: +(r.min * 375 / r.W).toFixed(2), phoneMaxPx: +(r.max * 375 / r.W).toFixed(2) }));
  if (shots.includes('direct')) {
    const q = await (await b.newContext({ viewport: { width: 375, height: 760 }, isMobile: true, deviceScaleFactor: 2, hasTouch: true })).newPage();
    await q.goto('file://' + path.resolve(file)); await q.waitForTimeout(200); await q.screenshot({ path: `${out}.direct.png` });
    console.log('direct', JSON.stringify(await q.evaluate(() => { const s = document.documentElement; return { innerWidth, layout: s.getBoundingClientRect().width, scale: visualViewport.scale, visible: visualViewport.width }; }))); }
  await b.close();
})();
