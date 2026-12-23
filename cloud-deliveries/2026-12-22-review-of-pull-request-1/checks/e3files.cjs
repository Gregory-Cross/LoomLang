/* The E3 files, the trials in byte-cases.json and the reference's own a3b starts, for compare.cjs.
 * Usage: node e3files.cjs REPOSITORY > e3.jsonl */
"use strict";
const fs = require("node:fs"), root = process.argv[2], E3 = `${root}/compiler/m2/editions/E3/`;
const parse = (t) => JSON.parse(t, (_, v, c) => (typeof v === "number" ? BigInt(c.source) : v));
const write = (d) => JSON.stringify(d, (_, v) => (typeof v === "bigint" ? JSON.rawJSON(String(v)) : v));
const put = (name, bytes) => console.log(JSON.stringify({ name, base64: Buffer.from(bytes).toString("base64") }));
for (const dir of ["derived", "gaps", "mixed", "prices"]) for (const f of fs.readdirSync(E3 + dir).sort()) put(`${dir}/${f}`, fs.readFileSync(`${E3}${dir}/${f}`));
const c = parse(fs.readFileSync(`${E3}byte-cases.json`, "utf8"));
for (const { offer } of [...c.reports, ...c.interruptions]) put(`byte-cases ${offer.start}`, write(offer) + "\n");
for (const s of parse(fs.readFileSync(`${root}/reference/ocaml/a3b-program-starts.json`, "utf8"))) put(`a3b suite ${s.start}`, write(s));
