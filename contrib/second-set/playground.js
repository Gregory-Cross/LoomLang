// The playground's evaluator for public.py: prints one line with the ending, the result and the amounts paid.
// usage: node playground.js [--linked-exact] START.json   Exit 2: the start is refused. It keeps every step in memory.
const Loom = require("../../playground/loom.js");
const linked = process.argv.includes("--linked-exact");
const file = process.argv.slice(2).find((x) => x !== "--linked-exact");
const line = (x) => typeof x === "bigint" ? String(x) : Array.isArray(x) ? "[" + x.map(line).join(",") + "]"
  : x && typeof x === "object" ? "{" + Object.keys(x).map((k) => JSON.stringify(k) + ":" + line(x[k])).join(",") + "}" : JSON.stringify(x);
const shown = (v) => (v.kind === "natural" ? v.value : Loom.show(v));
try {
  const start = Loom.readStart(Loom.decode(require("fs").readFileSync(file)));
  const { run, refused } = Loom.admit(start, linked ? "linked-exact" : "ordinary");
  if (refused) throw new Loom.DocumentError("refused before the run: " + refused.cause);
  while (run.next());
  const end = run.outcome, out = {};
  if (end.kind === "result") Object.assign(out, { end: "returned", result: shown(end.value) });
  else if (end.kind === "failure") Object.assign(out, { end: "failed", failure: { held: [], payload: { definition: end.definition, arguments: end.arguments.map(shown) } } });
  else Object.assign(out, end.axis ? { end: "cut", stop: { axis: end.axis } } : { end: "interrupted", stop: { cause: end.cause } });
  out.paid = { work: start.grant.get("W") - run.work, construction: start.grant.get("C") - run.construction };
  if (linked) Object.assign(out, { selected_debit: run.sample.debit, available: run.sample.available });
  console.log(line(out));
} catch (e) {
  if (!(e instanceof Loom.DocumentError)) throw e;
  console.error(e.message); process.exitCode = 2;
}
