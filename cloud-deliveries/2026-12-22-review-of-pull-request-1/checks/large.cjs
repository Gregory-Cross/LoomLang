/* Large and byte-level starts at the limits of PROGRAM-INPUT.md. Usage: node large.cjs > large.jsonl */
"use strict";
const put = (name, d, expect, spell = (t) => Buffer.from(t)) => { d.start = name; console.log(JSON.stringify({ name, base64: spell(JSON.stringify(d)).toString("base64"), expect })); };
const base = (profile = "a3b-pair") => ({ batch: "Large", start: "S", context: { admission: "A0", admission_map: "M0", build: "B0", descriptors: { canonical: "K0", hash: "H0", profile }, export: "b", program: "P", schedule: "no-external-interruption", scope: "serial-root" },
  pool: { five: 5 }, admissions: { h: "five" }, offered: ["h"], grant: { W: 50, C: 50 }, declarations: [["ch", 2]], program: { entry: "d", definitions: { d: { parameters: ["p"], root: "r", sites: { r: ["local", "d.p"] } } } }, selection: ["d", "r", 1], builtin_pool: [] });
const wide = (d, n, item = "five") => { d.pool.w = ["tuple", Array(n).fill(item)]; d.admissions.h = "w"; return d; };
const lengthOf = (d) => { d.program.definitions.d.sites = { r: ["length", "a"], a: ["local", "d.p"] }; return d; };
put("walk of 100000 places", lengthOf(wide(base(), 99999)), ["result", 99999, [20, 17], 3]); // entry 1, read 1, 1+17
put("walk of 100001 places", lengthOf(wide(base(), 100000)), ["tool"]);
{ const d = lengthOf(wide(base(), 99998)); d.program.definitions.f = { parameters: ["q"], root: "a", sites: { a: ["literal", "five"] } }; put("walk of 100000 with a literal nobody reaches", d, ["result", 99998, [20, 17], 3]); }
{ const d = lengthOf(wide(base(), 99999)); d.program.definitions.f = { parameters: ["q"], root: "a", sites: { a: ["literal", "five"] } }; put("walk of 100001 with that literal", d, ["tool"]); }
const chain = (n) => { const d = base(); let last = "five"; for (let i = 1; i < n; i++) { d.pool[`c${i}`] = ["tuple", [last]]; last = `c${i}`; } return [d, last]; };
{ const [d, last] = chain(100000); d.builtin_pool = [last]; put("reserved chain of 100000 labels", d, ["result", 5, [2, 0], 2]); }
{ const [d, last] = chain(100001); d.builtin_pool = [last]; put("reserved chain of 100001 labels", d, ["tool"]); }
{ const [d, last] = chain(60000); d.admissions.h = last; lengthOf(d); put("input nested 60000 deep", d, ["result", 1, [4, 1], 3]); }
const faults = (n, input) => { const d = base(); d.pool.x = ["case", "ch", 2, 9, "five"]; d.pool.w = ["tuple", Array(n).fill("x")]; d.builtin_pool = ["w"]; if (input) d.admissions.h = "x"; return d; };
put("100000 faults in builtin_pool", faults(100000), ["tool"]);
put("100001 faults in builtin_pool", faults(100001), ["tool"]);
put("100000 faults there and one in the input", faults(100000, true), ["tool"]);
{ const d = base(); d.pool.five = "@"; d.grant = { W: 9, C: 9 }; put("number of 20001 digits", d, undefined, (t) => Buffer.from(t.replace('"@"', "1" + "0".repeat(20000)))); }
const pad = (n, c = " ") => (t) => { const b = Buffer.from(t), room = n - b.length; return c === " " ? Buffer.concat([b, Buffer.alloc(room, 32)]) : Buffer.from(t.replace('"B0"', `"${c.repeat(Math.floor((room + 2) / Buffer.byteLength(c)))}${"a".repeat((room + 2) % Buffer.byteLength(c))}"`)); };
put("8000000 bytes", base(), ["result", 5, [2, 0], 2], pad(8000000));
put("8000001 bytes", base(), ["tool"], pad(8000001));
put("8000000 bytes in 3-byte characters", base(), ["result", 5, [2, 0], 2], pad(8000000, "⟨"));
put("8000001 bytes in 3-byte characters", base(), ["tool"], pad(8000001, "⟨"));
const raw = (...bytes) => (t) => { const b = Buffer.from(t), at = b.indexOf('"B0"') + 1; return Buffer.concat([b.subarray(0, at), Buffer.from(bytes), b.subarray(at)]); };
for (const [name, bytes, ok] of [["overlong slash", [0xc0, 0xaf]], ["surrogate D800", [0xed, 0xa0, 0x80]], ["above 10FFFF", [0xf4, 0x90, 0x80, 0x80]], ["cut character", [0xe2, 0x9f]], ["lone continuation", [0x80]], ["FFFF", [0xef, 0xbf, 0xbf], 1], ["10FFFF", [0xf4, 0x8f, 0xbf, 0xbf], 1], ["byte 7F", [0x7f], 1], ["U+202E", [0xe2, 0x80, 0xae], 1], ["U+FEFF inside", [0xef, 0xbb, 0xbf], 1]])
  put(`bytes: ${name}`, base(), ok ? ["result", 5, [2, 0], 2] : ["tool"], raw(...bytes));
