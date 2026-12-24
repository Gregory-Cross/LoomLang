// node draw.cjs EVALUATOR SEED COUNT OUT.jsonl   Draws programs of edition 4. Cuts and interruptions are set from the
// record of the reference evaluator, never from the playground.
"use strict";
const fs = require("node:fs"), os = require("node:os");
const S = require("./sides.cjs");
const [evaluator, seed, count, out] = process.argv.slice(2);
let state = Number(seed) >>> 0;
const rnd = () => { state = (state + 0x6d2b79f5) >>> 0; let t = state; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const int = (n) => Math.floor(rnd() * n), pick = (a) => a[int(a.length)], chance = (p) => rnd() < p;
const digits = (n) => { let v = 1n; for (let i = 1; i < n; i++) v = v * 2n + BigInt(int(2)); return v; };
function number() {
  const k = int(12);
  if (k < 2) return 0n;
  if (k < 4) return BigInt(1 + int(9));
  if (k < 6) { const e = BigInt(1 + int(130)); return pick([(1n << e) - 1n, 1n << e, (1n << e) + 1n]); }
  if (k < 7) return digits(200 + int(1500));
  return digits(1 + int(chance(0.5) ? 8 : 70));
}
const amount = () => chance(0.2) ? digits(1 + int(40)) : chance(0.3) ? pick([1n, 2n, 3n, 4n, 7n, 8n, 15n, 16n, 63n, 64n, 65n]) : BigInt(int(90));
const OLD = ["add", "sub", "compare"], NEW = ["mul", "divmod", "shl", "shr", "and", "or", "xor"];

function program(i) {
  const pool = new Map(), byValue = new Map(), declarations = chance(0.4) ? [["shape", 1 + int(4)]] : [];
  const label = (raw) => { const k = S.text(raw); if (!byValue.has(k)) { const l = `v${byValue.size}`; byValue.set(k, l); pool.set(l, raw); } return byValue.get(k); };
  if (chance(0.3)) label(0n);
  const names = ["d", ...["f", "g"].slice(0, int(3))], definitions = {};
  const arity = { d: 1 }; for (const n of names.slice(1)) arity[n] = 1 + int(3);
  const loops = new Set(names.slice(1).filter(() => chance(0.45)));
  function define(name) {
    const sites = {}; let n = 0, budget = 6 + int(18);
    const site = (form) => { const l = `n${n++}`; sites[l] = form; return l; };
    const literal = (v) => site(["literal", label(v)]);
    const read = (scope) => scope.length && chance(0.75) ? site(["local", pick(scope)]) : literal(number());
    const callable = names.slice(names.indexOf(name) + 1);
    // An operand of a primitive may not be an analysis.
    function expression(scope, depth, operand = false, last = false) {
      if (budget-- <= 0 || depth > 6) return read(scope);
      const k = rnd(), sub = (o = true) => expression(scope, depth + 1, o);
      if (k < 0.45) {
        const op = chance(0.8) ? pick(NEW) : pick(OLD);
        const left = sub();
        if (chance(0.06)) return site(["prim", op, [left, left]]);
        const right = (op === "shl" || op === "shr") && chance(0.75) ? literal(amount()) : op === "divmod" && chance(0.15) ? site(["prim", "sub", [literal(3n), literal(5n)]]) : sub();
        return site(["prim", op, [left, right]]);
      }
      if (k < 0.55) { const l = site(null); sites[l] = ["let", expression(scope, depth + 1), expression([...scope, `${name}.${l}`], depth + 1, operand, last)]; return l; }
      if (k < 0.63) return site(["tuple", Array.from({ length: int(4) }, () => sub(false))]);
      if (k < 0.70) return site(["get", sub(), literal(BigInt(int(3)))]);
      if (k < 0.73) return site(["length", sub()]);
      if (k < 0.78) return declarations.length && chance(0.5) ? site(["case", "shape", int(declarations[0][1]), sub(false)]) : site(["case", "option", int(2), sub(false)]);
      if (k < 0.88 && (!operand || chance(0.02))) {
        const l = site(null), arm = (j) => expression([...scope, `${name}.${l}.b${j}`], depth + 1, operand, last);
        const subject = chance(0.75) ? site(["prim", "compare", [sub(), sub()]]) : sub();
        const all = chance(0.5), arms = all ? [[0, arm(0)], [1, arm(1)], [2, arm(2)]] : [[int(3), arm(0)]];
        sites[l] = ["case_of", subject, "order", arms, all && chance(0.7) ? null : expression(scope, depth + 1, operand, last)];
        return l;
      }
      if (callable.length) { const t = pick(callable); return site(["call", t, Array.from({ length: arity[t] }, (_, j) => j === 0 && loops.has(t) ? literal(BigInt(int(14))) : sub(false))]); }
      return read(scope);
    }
    const parameters = Array.from({ length: arity[name] }, (_, j) => `p${j}`), own = parameters.map((p) => `${name}.${p}`);
    if (name !== "d" && loops.has(name)) {
      // Counts its first parameter down. The next turn stands in last place, or waits inside an operation; it can hand over to g and back.
      const l = "loop", partner = name === "f" && loops.has("g") && chance(0.6) && arity.g === arity.f ? "g" : name;
      sites[l] = null;
      const back = define.back ?? null;
      const target = name === "g" && back ? "f" : partner;
      if (partner === "g") define.back = true;
      const turn = () => { const a = [site(["prim", "sub", [site(["local", own[0]]), literal(1n)]])]; while (a.length < arity[target]) a.push(expression(own, 4)); return site(["call", target, a]); };
      const next = chance(0.7) ? turn() : site(["prim", pick(["add", "xor", "or", "divmod"]), [turn(), read(own)]]);
      sites[l] = ["case_of", site(["prim", "compare", [site(["local", own[0]]), literal(0n)]]), "order", [[2, next]], expression(own, 3)];
      return { parameters, root: l, sites };
    }
    if (name !== "d" && chance(0.35)) {
      const rules = [];
      if (chance(0.8)) rules.push({ patterns: parameters.map((_, j) => j === 0 ? ["con", "option", int(2), [["var", "x"]]] : ["var", `y${j}`]), body: expression([`${name}.r0.x`, ...parameters.slice(1).map((_, j) => `${name}.r0.y${j + 1}`)], 3) });
      if (chance(0.75) || !rules.length) { const r = rules.length; rules.push({ patterns: parameters.map((_, j) => ["var", `z${j}`]), body: expression(parameters.map((_, j) => `${name}.r${r}.z${j}`), 3) }); }
      return { parameters, rules, sites };
    }
    return { parameters, root: expression(own, name === "d" ? 0 : 2, false, true), sites };
  }
  define.back = null;
  for (const n of names) definitions[n] = define(n);
  const input = label(number());
  if (chance(0.15)) label(["tuple", []]);
  const priced = Object.entries(definitions).flatMap(([d, x]) => Object.entries(x.sites).filter(([, f]) => !["let", "case_of"].includes(f[0])).map(([s]) => [d, s]));
  return {
    batch: "drawn", start: `p${i}`,
    context: { admission: "A", admission_map: "M", build: "B", descriptors: { canonical: "K0", hash: "H0", profile: "a4-pair" }, export: "b", program: "P", schedule: "no-external-interruption", scope: "serial-root" },
    pool: Object.fromEntries(pool), admissions: { h: input }, offered: ["h"], builtin_pool: [], grant: { W: 10n ** 9n, C: 10n ** 6n },
    declarations, program: { entry: "d", definitions }, selection: [...pick(priced), 1 + int(2)],
  };
}
const bytes = (d) => Buffer.from(JSON.stringify(d, (_, v) => (typeof v === "bigint" ? JSON.rawJSON(v.toString()) : v)) + "\n");

(async () => {
  const docs = Array.from({ length: Math.ceil(Number(count) * 1.15) }, (_, i) => program(i)), kinds = {};
  const plans = docs.map(() => [rnd(), rnd(), rnd(), rnd()]); // drawn before anything runs at once
  let next = 0;
  await Promise.all(Array.from({ length: os.cpus().length }, async () => {
    while (next < docs.length) {
      const i = next++, d = docs[i], [a, b, c, e] = plans[i];
      const ref = S.theirs(await S.launch(evaluator, bytes(d), "ordinary", 1.5e6, 2));
      if (ref.kind.includes("too long")) { docs[i] = null; continue; } // more than 1.5 MB of record or 2 s; so another machine can keep a few others
      let kind = ref.kind === "run" ? "whole" : ref.kind;
      if (ref.kind === "run" && a >= 0.3) {
        const list = ref.steps.filter((s) => NEW.includes(s.op)), from = list.length && c < 0.8 ? list : ref.steps;
        const s = from[Math.floor(b * from.length)], before = [10n ** 9n - s.before[0], 10n ** 6n - s.before[1]];
        const last = ref.steps.at(-1);
        if (a < 0.5 || s.asked === null || s.asked[0] === null) {
          kind = `ordered ${["before-quote", "hold", "commit"][Math.floor(e * 3)]}`;
          d.context.schedule = { selection: [...s.site.split("."), s.visit], after: kind.slice(8), cause: "drawn" };
        } else if (a < 0.72 || !s.asked[1]) { const by = [0n, 1n, 2n, s.asked[0] / 2n][Math.floor(e * 4)]; d.grant.W = before[0] + s.asked[0] - by > 0n ? before[0] + s.asked[0] - by : 0n; kind = by === 0n ? "work to the last unit" : "work short"; }
        else { const by = e < 0.3 ? 0n : 1n; d.grant.C = before[1] + s.asked[1] - by; kind = by === 0n ? "construction to the last unit" : "construction short"; }
        if (d.grant.C > 10n ** 6n) d.grant.C = 10n ** 6n; // no answer of more than a million digits
        if (d.grant.W > 10n ** 9n) d.grant.W = 10n ** 9n;
        if (c > 0.9 && last && d.context.schedule !== "no-external-interruption") d.grant.W = before[0] + (s.asked?.[0] ?? 0n) - 1n < 0n ? 0n : before[0] + (s.asked?.[0] ?? 0n) - 1n;
      }
      kinds[kind] = (kinds[kind] ?? 0) + 1;
    }
  }));
  const long = docs.filter((d) => !d).length;
  docs.splice(0, docs.length, ...docs.filter((d) => d).slice(0, Number(count)));
  fs.writeFileSync(out, Buffer.concat(docs.map(bytes)));
  console.log(`drawn with seed ${seed}: ${docs.length} documents (${long} left out: more than 1.5 MB of record or 2 seconds). Plans, before the last ones over the count fall away: ${Object.entries(kinds).sort().map(([k, v]) => `${k} ${v}`).join(", ")}`);
})();
