/* Random start documents for edition 3. Usage: node random.cjs SEED COUNT > file.jsonl
 * Well-formed programs with calls, lets, analyses and rules on both profiles; grants near the real
 * price; stops at random steps; about a third get one to three changes that may break a rule. */
"use strict";
let state = BigInt(process.argv[2]) * 2654435761n + 1n; const count = Number(process.argv[3]);
const next = () => { state ^= (state << 13n) & 0xffffffffffffffffn; state ^= state >> 7n; state ^= (state << 17n) & 0xffffffffffffffffn; return state; };
const r = (n) => Number(next() % BigInt(n)), pick = (a) => a[r(a.length)], chance = (p) => r(100) < p;
const CH = [["ch", 2], ["one", 1], ["tri", 3], ["option", 2], ["order", 3], ["truth", 2]];
function make(i) {
  const rich = chance(70), profile = rich ? "a3b-pair" : "a3a-pair";
  const pool = {}, seen = new Set(), labels = [];
  const put = (l, v) => { const k = JSON.stringify(v); if (!seen.has(k)) { seen.add(k); pool[l] = v; labels.push(l); } };
  for (let k = 0, n = 2 + r(4); k < n; k++) { const v = r([2, 8, 70, 40000][r(4)]); const l = `n${k}`; if (seen.has(String(v))) continue; seen.add(String(v)); labels.push(l);
    pool[l] = chance(20) ? ["natural", v.toString(2).length, [...v.toString(2)].reverse().join("")] : v; }
  for (let k = 0, n = r(5); k < n; k++) { if (chance(50)) put(`t${k}`, ["tuple", Array.from({ length: r(4) }, () => pick(labels))]); else { const [c, m] = pick(CH); put(`c${k}`, ["case", c, m, r(m), pick(labels)]); } }
  const defs = {}, names = ["d", "f", "g", "h"].slice(0, 1 + r(4)); const arity = {}, isRuled = {};
  for (const n of names) { arity[n] = n === "d" ? 1 : 1 + r(3); isRuled[n] = rich && n !== "d" && chance(50); }
  for (const n of names) {
    const sites = {}; let c = 0; const fresh = () => `s${c++}`;
    const parameters = Array.from({ length: arity[n] }, (_, k) => `p${k}`);
    const gen = (depth, scope, operand) => { // operand: must not be an analysis (mostly)
      const me = fresh(); sites[me] = null; let form;
      const forms = depth <= 0 ? ["local", "local", "literal"] : ["local", "literal", "prim", "prim", "prim", "tuple", "case", "length", "get", "get", "let", "let", "call", "call", ...(rich && (!operand || chance(4)) ? ["case_of", "case_of", "case_of", "case_of"] : [])];
      form = pick(forms); if (form === "local" && !scope.length) form = "literal";
      const sub = (o = false, s = scope) => gen(depth - 1, s, o);
      if (form === "local") sites[me] = ["local", pick(scope)];
      else if (form === "literal") sites[me] = ["literal", pick(labels)];
      else if (form === "prim") { const a = sub(true); sites[me] = ["prim", pick(["add", "sub", "compare"]), [a, chance(15) ? a : sub(true)]]; }
      else if (form === "tuple") sites[me] = ["tuple", Array.from({ length: r(4) }, () => sub())];
      else if (form === "case") { const [ch, m] = pick(CH); sites[me] = ["case", ch, r(m), sub()]; }
      else if (form === "length") sites[me] = ["length", sub(true)];
      else if (form === "get") sites[me] = ["get", sub(true), sub(true)];
      else if (form === "let") { const a = sub(); sites[me] = ["let", a, sub(operand, [...scope, `${n}.${me}`])]; }
      else if (form === "call") { const t = pick(names); sites[me] = ["call", t, Array.from({ length: arity[t] }, () => sub())]; }
      else { const s = sub(), [ch, m] = pick(CH), all = chance(40); const arms = []; for (let k = 0; k < m; k++) if (all || chance(50)) arms.push(k); if (chance(40)) arms.reverse();
        sites[me] = ["case_of", s, ch, arms.map((k, at) => [k, sub(operand, [...scope, `${n}.${me}.b${at}`])]), arms.length === m && chance(70) ? null : sub(operand)]; }
      return me;
    };
    if (!isRuled[n]) defs[n] = { parameters, root: gen(1 + r(4), parameters.map((p) => `${n}.${p}`), false), sites };
    else defs[n] = { parameters, rules: Array.from({ length: 1 + r(4) }, (_, k) => { const vars = [];
      const pat = (d) => { if (d === 0 || chance(55)) { const v = `x${vars.length}`; vars.push(`${n}.r${k}.${v}`); return ["var", v]; } const [ch, m] = pick(CH); return ["con", ch, r(m), chance(35) ? [] : [pat(d - 1)]]; };
      const patterns = parameters.map(() => pat(3)); return { patterns, body: gen(1 + r(3), vars, false) }; }), sites };
  }
  const sitesOf = (n) => ["entry", ...Object.keys(defs[n].sites)], anySite = () => { const n = pick(names); return [n, pick(sitesOf(n)), 1 + r(chance(70) ? 1 : 4)]; };
  const priced = () => { for (let k = 0; k < 50; k++) { const s = anySite(); if (s[1] === "entry" ? s[0] === "d" : !["let", "case_of"].includes(defs[s[0]].sites[s[1]][0])) return s; } return ["d", "entry", 1]; };
  const doc = { batch: "Review", start: `R${i}`, context: { admission: "A0", admission_map: "M0", build: "B0", descriptors: { canonical: "K0", hash: "H0", profile }, export: "b", program: "P",
    schedule: chance(25) ? { selection: priced(), after: pick(["before-quote", "hold", "commit"]), cause: "c" } : "no-external-interruption", scope: "serial-root" },
    pool, admissions: { h: pick(labels) }, offered: ["h"], grant: { W: r([30, 120, 400, 1000][r(4)]), C: r([4, 20, 200, 2000][r(4)]) }, declarations: [["ch", 2], ["one", 1], ["tri", 3]],
    program: { entry: "d", definitions: defs }, selection: chance(97) ? priced() : anySite(), builtin_pool: chance(30) ? [pick(labels)] : [] };
  if (chance(33)) for (let k = 0, n = 1 + r(3); k < n; k++) pick([
    () => { delete doc.grant[pick(["W", "C"])]; }, () => { doc.offered = ["other"]; }, () => { doc.declarations.push([pick(["ch", "order", "new"]), r(4)]); }, () => { doc.declarations = doc.declarations.filter(([c]) => c !== "tri"); },
    () => { doc.declarations[0] = ["ch", r(4)]; }, () => { doc.selection[2] = 0; }, () => { doc.selection[1] = "nowhere"; }, () => { doc.context.descriptors.profile = pick(["a3a-pair", "a3b-pair"]); },
    () => { const n = pick(names); if (!Object.keys(defs[n].sites).length) return; const s = pick(Object.keys(defs[n].sites)); const e = defs[n].sites[s]; if (e[0] === "case") e[2] = r(5); else if (e[0] === "case_of") { if (chance(50) && e[3].length) e[3][0][0] = r(4); else if (e[3].length) e[3].push([...e[3][0]]); } else if (e[0] === "local") e[1] = `${n}.p0`; else if (e[0] === "literal") e[1] = pick(["n0", "zz"]); },
    () => { const n = names.find((x) => defs[x].rules?.length); if (n) { const q = pick(defs[n].rules).patterns; if (chance(50)) q.push(["var", pick(["x0", "extra"])]); else q[0] = pick([["con", "nope", 0, []], ["con", "ch", 5, []], ["var", "x1"], ["con", "ch", 0, [["con", "tri", 3, []]]]]); } },
    () => { const l = Object.keys(pool).find((x) => pool[x][0] === "case"); if (l) pool[l][pick([2, 3])] = r(5); }, () => { const n = pick(names); if (defs[n].rules) defs[n].rules = []; },
    () => { const n = pick(names); defs[n].sites.stray = ["literal", "n0"]; }, () => { const n = pick(names); defs[n].parameters[0] = pick(["entry", "s0", "p1"]); } ])();
  return { name: `random ${process.argv[2]}/${i}`, text: JSON.stringify(doc) };
}
for (let i = 0; i < count; i++) console.log(JSON.stringify(make(i)));
