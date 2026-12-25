/*
 * Edition 4 without a reference evaluator: prices, possible sizes, limits of
 * the page and messages, each worked out by hand from the edition's page.
 *
 *     node edition4.mjs [LOOM.js]
 *
 * Exit code 0: every line begins with "=".
 */
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

const engine = process.argv[2] ? resolve(process.argv[2]) : fileURLToPath(new URL("../loom.js", import.meta.url));
const Loom = createRequire(import.meta.url)(engine);
const SOME = 10n ** 12n;

function start({ op, x, y, pool = {}, sites = {}, definitions = {}, operands = ["left", "right"], W = SOME, C = SOME, schedule = "no-external-interruption", profile = "a4-pair" }) {
  const document = {
    batch: "edition4", start: "s",
    context: { admission: "A", admission_map: "M", build: "B", descriptors: { canonical: "K0", hash: "H0", profile }, export: "b", program: "P", schedule, scope: "serial-root" },
    pool: { x, ...(y !== undefined && { y }), ...pool }, admissions: { h: "x" }, offered: ["h"], builtin_pool: [], grant: { W, C }, declarations: [],
    program: { entry: "d", definitions: { d: { parameters: ["p"], root: "n", sites: { n: ["prim", op, operands], left: ["local", "d.p"], ...(y !== undefined && { right: ["literal", "y"] }), ...sites } }, ...definitions } },
    selection: ["d", "n", 1],
  };
  return JSON.stringify(document, (_, v) => (typeof v === "bigint" ? JSON.rawJSON(v.toString()) : v));
}
function run(given, L = Loom) {
  try {
    const { run: r, refused } = L.admit(L.readStart(start(given)));
    if (refused) return { refused };
    while (r.next());
    return { r, last: r.events.at(-1), result: r.outcome.kind === "result" ? Loom.show(r.outcome.value, 100) : null };
  } catch (error) {
    if (error instanceof L.DocumentError) return { message: error.message };
    throw error;
  }
}
const text = (v) => JSON.stringify(v, (_, x) => (typeof x === "bigint" ? Number(x) : x));
let bad = 0;
const check = (name, found, wanted) => {
  const same = text(found) === text(wanted);
  if (!same) bad++;
  console.log(`${same ? "=" : "x"} ${name}${same ? "" : `: ${text(found)}, not ${text(wanted)}`}`);
};
/** Two equal numbers are one value of the pool, so one name is read twice. */
const same = (op, x, y) => (x === y ? { op, x, operands: ["left", "left"] } : { op, x, y });
const big = (digits) => (1n << BigInt(digits)) - 1n;

// Answers and prices. The first six stand in E4-b and E4-i.
for (const [op, x, y, result, price] of [
  ["mul", 2, 2, "4", [56, 3]], ["mul", 3, 3, "9", [56, 4]], ["mul", 12, 5, "60", [87, 6]],
  ["divmod", 1, 2, "⟨0,1⟩", [45, 5]], ["divmod", 13, 3, "⟨4,1⟩", [85, 7]], ["and", 13, 6, "4", [34, 3]],
  ["divmod", 7, 0, "⟨0,7⟩", [8, 3]],
  ["divmod", 4, 7, "⟨0,4⟩", [77, 7]], // equal widths: a funded division, though 4 < 7
  ["shl", 0, 9, "0", [19, 1]], ["shl", 0, 2n ** 70n, "0", [86, 1]], ["shl", 1, 4, "16", [43, 5]],
  ["shr", 5, 2, "1", [25, 1]], // near: 2 fits into the width of a = 3
  ["shr", 5, 3, "0", [25, 1]], // near, though nothing is left
  ["shr", 5, 4, "0", [24, 1]], // far
  ["or", 5, 2, "7", [28, 3]], ["xor", 5, 4, "1", [33, 1]],
]) {
  const { last, result: got } = run(same(op, x, y));
  check(`${x} ${op} ${y}`, [got, last.debit], [result, price]);
}
check("7 divided by a computed 0", (({ last, result }) => [result, last.debit])(run({ op: "divmod", x: 7, y: 3, pool: { five: 5 }, operands: ["left", "zero"], sites: { zero: ["prim", "sub", ["right", "five"]], five: ["literal", "five"] } })), ["⟨0,7⟩", [8, 3]]);
check("a tuple divided by 0 is no pair", (({ last, result }) => [result, last.debit])(run({ op: "divmod", x: 0, operands: ["t", "left"], sites: { t: ["tuple", []] } })), ["option.0(⟨⟩)", [3, 0]]);

// Refused for work, 3 units being gone for the entry and the reads: S of table E4-b.
const possible = ({ last: { price, possible: p, certified } }) => [price, p.members ?? [p.low, p.high], !!certified];
check("possible sizes, mul 1 by 5", possible(run({ op: "mul", x: 1, y: 5, W: 13 })), [[55, null], [1, 3], false]);
check("possible sizes, mul 2 by 2", possible(run({ ...same("mul", 2, 2), W: 13 })), [[56, null], [3, 4], false]);
check("possible sizes, 13 divided by 3", possible(run({ op: "divmod", x: 13, y: 3, W: 13 })), [[85, null], [6, 8], false]);
check("possible sizes, 7 or 5: only one", possible(run({ op: "or", x: 7, y: 5, W: 13 })), [[33, 3], [3], false]);
check("possible sizes, 5 xor 4: equal lengths", possible(run({ op: "xor", x: 5, y: 4, W: 13 })), [[33, null], [1, 2], false]);
check("1 shifted by 4 with 2 left: a price", possible(run({ op: "shl", x: 1, y: 4, W: 5 })), [[43, null], [5, 8], false]);
check("1 shifted by 4 with 1 left: none", possible(run({ op: "shl", x: 1, y: 4, W: 4 })), [[null, null], ["2^2 + 1", "2^3 + 1 − 1"], true]);

// The limits of the page come after every refusal and after a stop at hold (E4-e).
const ends = ({ r, last, result }) => [r.outcome.kind, r.outcome.axis ?? (r.outcome.kind === "incomplete" ? "" : r.outcome.cause ?? result), last.debit[0] > 0n];
const hold = { selection: ["d", "n", 1], after: "hold", cause: "test" };
for (const [op, x, y] of [["mul", big(600000), big(600000) - 1n], ["divmod", big(1100000), 5], ["or", big(1100000), 7], ["shl", 1, 1000001]]) {
  check(`${op} over the limit, C = 5`, ends(run({ op, x, y, C: 5 })), ["stop", "construction", false]);
  check(`${op} over the limit, stop at hold`, ends(run({ op, x, y, schedule: hold })), ["stop", "test", false]);
  check(`${op} over the limit`, ends(run({ op, x, y })), ["incomplete", "", false]);
}
{
  // A price with more than a million digits is refused like any other. (The page once gave up there.)
  const y = big(1000004);
  check("a shift with a very long price, W too small", ends(run({ op: "shl", x: 1, y, W: 1n << 1000003n })), ["stop", "work", false]);
  check("the same, C too small", ends(run({ op: "shl", x: 1, y, W: 1n << 1000006n, C: 5 })), ["stop", "construction", false]);
  // Every step notes what is left, so long allowances count towards the 1 GB: 3,400,000 digits a step here.
  const f = { parameters: ["m"], root: "k", sites: { k: ["call", "f", ["l"]], l: ["local", "f.m"] } };
  const { r } = run({ x: 1, y: 2, W: 1n << 3400000n, sites: { n: ["call", "f", ["left"]], right: undefined }, definitions: { f } });
  check("a long allowance in a loop without end", [r.outcome.kind, r.events.length > 2000 && r.events.length < 2400], ["incomplete", true]);
}
check("a short answer from long numbers", ends(run({ op: "and", x: big(1100000), y: 7 })), ["result", "7", true]);
{
  // 12,000 turns: more than 100,000 steps, all in last place.
  const sites = { n: ["call", "f", ["left", "right"]] };
  const f = {
    parameters: ["m", "s"], root: "k",
    sites: {
      k: ["case_of", "c", "order", [[2, "again"]], "end"], c: ["prim", "compare", ["i", "z"]], i: ["local", "f.m"], z: ["literal", "zero"], end: ["local", "f.s"],
      again: ["call", "f", ["less", "more"]], less: ["prim", "sub", ["j", "o"]], j: ["local", "f.m"], o: ["literal", "one"], more: ["prim", "xor", ["t", "q"]], t: ["local", "f.s"], q: ["literal", "one"],
    },
  };
  const { r, result, last } = run({ x: 12000, y: 6, pool: { zero: 0, one: 1 }, sites, definitions: { f } });
  let waiting = 0;
  for (let frame = last.waiting; frame; frame = frame.up) waiting++;
  check("a loop of 120,008 steps", [result, r.events.length, r.activations, waiting <= 1], ["6", 120008, 12002, true]);
}

{
  // f(x) inside an addition: while f's body runs, the page lists the call and the addition.
  const inside = { sites: { left: ["call", "f", ["v"]], v: ["local", "d.p"] }, definitions: { f: { parameters: ["m"], root: "b", sites: { b: ["local", "f.m"] } } } };
  const { r, result } = run({ op: "add", x: 4, y: 3, ...inside });
  const kinds = [];
  for (let frame = r.events.find((e) => e.site.name === "f.b").waiting; frame; frame = frame.up) kinds.push(frame.kind);
  check("a call inside an addition waits, and so does the addition", [result, kinds], ["7", ["call", "operands"]]);
  // Now f ends with a call of g, which takes f's place; the addition still gets the value.
  const g = { parameters: ["k"], root: "h", sites: { h: ["local", "g.k"] } };
  const handed = { ...inside, definitions: { f: { parameters: ["m"], root: "b", sites: { b: ["call", "g", ["m1"]], m1: ["local", "f.m"] } }, g } };
  check("a call handed over inside an addition", run({ op: "add", x: 4, y: 3, ...handed }).result, "7");
}
{
  // The quotient, the remainder and the pair are new values 1, 2 and 3.
  const { r, last } = run({ op: "divmod", x: 13, y: 3 });
  check("names of the three values of a division", [...last.value.fields, last.value].map((v) => r.name(v)), [["formed", 1], ["formed", 2], ["formed", 3]]);
}

{
  // The borders of the three limits, on the engine read again with small ones. 1 shifted by 29 has 4 steps
  // and 30 digits; what is left of W and C takes 20 digits a step, so 4 * 20 + 30 = 110 digits are kept.
  const small = (limits) => {
    let source = readFileSync(engine, "utf8");
    for (const [name, value] of Object.entries(limits)) {
      const cut = source.replace(new RegExp(`(const ${name} = )[0-9]+`), `$1${value}`);
      if (cut === source) throw new Error(`no ${name} in loom.js`);
      source = cut;
    }
    const module = { exports: {} };
    new Function("module", source)(module);
    const { r } = run({ op: "shl", x: 1, y: 29, W: 512, C: 512 }, module.exports);
    return [r.outcome.kind, r.events.length];
  };
  check("30 digits, limit 30", small({ E4_BITS: 30 }), ["result", 4]);
  check("30 digits, limit 29", small({ E4_BITS: 29 }), ["incomplete", 4]);
  check("4 steps, limit 4", small({ E4_EVENTS: 4 }), ["result", 4]);
  check("4 steps, limit 3", small({ E4_EVENTS: 3 }), ["incomplete", 3]);
  check("110 digits kept, limit 110", small({ E4_KEPT: 110 }), ["result", 4]);
  check("110 digits kept, limit 109", small({ E4_KEPT: 109 }), ["incomplete", 4]);
}

// Messages name the edition of the document and lead from 3 to 4.
const says = (given, part) => { const { message = "" } = run(given); check(`message: ${part}`, message.includes(part) ? part : message, part); };
says({ op: "mul", x: 2, y: 3, profile: "a3b-pair" }, 'mul came with edition 4, which a start asks for with "profile": "a4-pair"');
says({ op: "div", x: 2, y: 3, profile: "a3b-pair" }, 'There is no "div"; edition 4, "profile": "a4-pair", also has mul, divmod, shl, shr, and, or, xor');
says({ op: "pow", x: 2, y: 3 }, "there is no primitive \"pow\"; those of edition 4 are add, sub, compare, mul, divmod, shl, shr, and, or, xor");
says({ op: "mul", x: 2, y: 3, sites: { left: ["read", "d.p"] } }, "is not a form of edition 4");
says({ op: "add", x: 2, y: 3, sites: { left: ["read", "d.p"] }, profile: "a3a-pair" }, "is not a form of edition 3");

console.log(bad ? `${bad} wrong` : "all as worked out by hand");
process.exit(bad ? 1 : 0);
