// node same-page.cjs OLD_PLAYGROUND NEW_PLAYGROUND REPOSITORY   In Chromium: does every start of edition 3 look the same, step for step?
// Both observers. Compared is the markup of everything under <main> but the line for the edition: steps 0 to 40 and the last one.
"use strict";
const fs = require("node:fs"), path = require("node:path"), crypto = require("node:crypto");
const { chromium } = require("playwright"), S = require("./sides.cjs");
const [old, fresh, repository] = process.argv.slice(2), E = path.join(repository, "compiler/m2/editions/E3");
const docs = [];
for (const f of ["tests/documents", "derived", "gaps", "mixed", "prices"]) for (const n of fs.readdirSync(path.join(E, f)).sort()) if (n.endsWith(".json")) docs.push([`${f}/${n}`, fs.readFileSync(path.join(E, f, n))]);
const cases = S.parse(fs.readFileSync(path.join(E, "byte-cases.json"), "utf8"));
for (const x of [...cases.reports, ...cases.interruptions]) docs.push([`byte-cases/${x.offer.start}`, Buffer.from(JSON.stringify(x.offer, (_, v) => typeof v === "bigint" ? JSON.rawJSON(v.toString()) : v))]);
const inPage = async ([bytes, linked]) => {
  const $ = (id) => document.getElementById(id), views = [], errors = [];
  addEventListener("error", (e) => errors.push(e.message));
  if ($("linked").checked !== linked) $("linked").click();
  const box = new DataTransfer(); box.items.add(new File([Uint8Array.from(atob(bytes), (c) => c.charCodeAt(0))], "start.json"));
  $("about").textContent = ""; $("file").files = box.files; $("file").dispatchEvent(new Event("change"));
  while (!$("about").textContent) await new Promise((r) => setTimeout(r));
  const look = () => { const m = document.querySelector("main").cloneNode(true); m.querySelector("#edition")?.remove(); m.querySelector("#example")?.remove(); m.querySelector("#editor")?.remove(); m.querySelector("#operations")?.remove(); return m.innerHTML.replace(/>\s+</g, "><"); };
  views.push(look());
  if (!$("run").hidden) {
    for (let i = 0; i < 40 && !$("forward").disabled; i++) { $("forward").click(); views.push(look()); }
    if (!$("last").disabled) { $("last").click(); views.push(look()); }
  }
  return { views, errors };
};
(async () => {
  const browser = await chromium.launch(); console.log(`Chromium ${browser.version()}`);
  const jobs = docs.flatMap(([n, b]) => [false, true].map((l) => [n, b.toString("base64"), l]));
  let next = 0, runs = 0, views = 0, same = 0; const kinds = new Map();
  await Promise.all([0, 1, 2, 3].map(async () => {
    const pages = await Promise.all([old, fresh].map(async (p) => { const x = await browser.newPage(); await x.goto("file://" + path.resolve(p, "index.html")); return x; }));
    while (next < jobs.length) {
      const [n, b, l] = jobs[next++];
      const [x, y] = await Promise.all(pages.map((p) => p.evaluate(inPage, [b, l])));
      runs++; views += x.views.length;
      const at = x.views.findIndex((v, i) => v !== y.views[i]);
      if (at < 0 && x.views.length === y.views.length && !x.errors.length && !y.errors.length) { same++; continue; }
      const u = x.views[at] ?? "", v = y.views[at] ?? ""; let i = 0; while (u[i] === v[i] && i < u.length) i++;
      const from = Math.max(0, i - 40), kind = `${u.slice(from, i + 90).replace(/\d+/g, "#")}  ->  ${v.slice(from, i + 90).replace(/\d+/g, "#")}`;
      kinds.set(kind, [...(kinds.get(kind) ?? []), `${n}${l ? " linked" : ""} step ${at}`]);
    }
  }));
  console.log(`Edition 3: ${docs.length} documents, ${runs} runs, ${views} views; the same ${same}, different ${runs - same}`);
  for (const [k, v] of kinds) console.log(`  ${v.length} runs, first ${v[0]}\n    ${k}`);
  await browser.close();
})();
