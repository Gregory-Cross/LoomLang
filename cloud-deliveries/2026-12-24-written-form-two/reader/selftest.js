"use strict";
// node selftest.js   The documents below were worked out by hand from EXACT.md and GAPS2.md.
const assert = require("node:assert");
const L = require("./loomtext.js");
let ran = 0;
const test = (name, work) => { try { work(); ran++; } catch (e) { console.log(`FAILED ${name}\n${e.message}`); process.exitCode = 1; } };
const END = "\ninput 1\ngrant 1 1";
const read = (text) => { const { doc, lines } = L.read(text); return { doc: JSON.parse(L.raw(doc)), lines, raw: L.raw(doc) }; };
/** The definition `name`, compared as text, so the order of members counts. */
const same = (title, text, name, expected) => test(title, () => assert.strictEqual(L.raw(L.read(text).doc.program.definitions[name]), JSON.stringify(expected)));
const sites = (title, body, expected, root = Object.keys(expected)[0]) =>
  same(title, `main(x) =${body}${END}`, "main", { parameters: ["x"], root, sites: expected });
const refused = (line, words, text) => test(`refused: ${words}`, () => {
  let said = null;
  try { L.read(text); } catch (e) { assert(e instanceof L.Refused, e.stack); said = e; }
  assert(said, `was read:\n${text}`);
  assert(said.message.includes(words) && said.line === line, `line ${said.line}: ${said.message}\nexpected line ${line}: ${words}`);
});

// ---------------------------------------------------------------- documents
test("a whole document, the first program of WRITE-TEXT", () => {
  const text = `# 1 + 2 + ... + n, carrying the sum along

main(n) = sum(n, 0)

sum(n, so_far) =
  if n = 0 then so_far
  else sum(n - 1, so_far + n)

input 10
grant 5000 500
`;
  const { doc, lines } = L.read(text);
  assert.strictEqual(L.raw(doc), '{"batch":"mine","start":"program","context":{"admission":"A0","admission_map":"M0","build":"B0",'
    + '"descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},"export":"b","program":"P0","schedule":"no-external-interruption","scope":"serial-root"},'
    + '"pool":{"0":0,"1":1,"10":10},"admissions":{"input":"10"},"offered":["input"],"grant":{"W":5000,"C":500},"declarations":[],'
    + '"program":{"entry":"main","definitions":{"main":{"parameters":["n"],"root":"body","sites":{'
    + '"body":["call","sum",["body-0","body-1"]],"body-0":["local","main.n"],"body-1":["literal","0"]}},'
    + '"sum":{"parameters":["n","so_far"],"root":"body","sites":{'
    + '"body":["case_of","body-look","order",[[1,"body-then"]],"body-else"],'
    + '"body-look":["prim","compare",["body-look-left","body-look-right"]],"body-look-left":["local","sum.n"],"body-look-right":["literal","0"],'
    + '"body-then":["local","sum.so_far"],'
    + '"body-else":["call","sum",["body-else-0","body-else-1"]],'
    + '"body-else-0":["prim","sub",["body-else-0-left","body-else-0-right"]],"body-else-0-left":["local","sum.n"],"body-else-0-right":["literal","1"],'
    + '"body-else-1":["prim","add",["body-else-1-left","body-else-1-right"]],"body-else-1-left":["local","sum.so_far"],"body-else-1-right":["local","sum.n"]}}}},'
    + '"selection":["main","entry",1],"builtin_pool":[]}');
  assert.strictEqual(lines["main.body"], 3);
  assert.strictEqual(lines["sum.body"], 6);
  assert.strictEqual(lines["sum.body-then"], 6);
  assert.strictEqual(lines["sum.body-else-1"], 7);
});
const X = ["local", "main.x"];
sites("let and guards", `
  let r = x[0]
  if r >= 1 then x
  if r != 1 then x
  r`, {
  r: ["let", "r-is", "body-if1"], "r-is": ["get", "r-is-of", "r-is-at"], "r-is-of": X, "r-is-at": ["literal", "0"],
  "body-if1": ["case_of", "body-if1-look", "order", [[0, "body-if2"]], "body-if1-then"],
  "body-if1-look": ["prim", "compare", ["body-if1-look-left", "body-if1-look-right"]],
  "body-if1-look-left": ["local", "main.r"], "body-if1-look-right": ["literal", "1"],
  "body-if2": ["case_of", "body-if2-look", "order", [[1, "body"]], "body-if2-then"],
  "body-if2-look": ["prim", "compare", ["body-if2-look-left", "body-if2-look-right"]],
  "body-if2-look-left": ["local", "main.r"], "body-if2-look-right": ["literal", "1"],
  body: ["local", "main.r"], "body-if2-then": X, "body-if1-then": X,
});
for (const [sign, arms, other] of [["<", [[0, "t"]], "e"], [">", [[2, "t"]], "e"], ["=", [[1, "t"]], "e"], ["<=", [[2, "e"]], "t"], [">=", [[0, "e"]], "t"], ["!=", [[1, "e"]], "t"]]) {
  sites(`question ${sign}`, ` q:if a:x ${sign} b:x then t:x else e:x`, { q: ["case_of", "q-look", "order", arms, other], "q-look": ["prim", "compare", ["a", "b"]], a: X, b: X, ...(other === "e" ? { t: X, e: X } : { e: X, t: X }) });
}
sites("is names the content", " if x is option.1(v) then v else x", {
  body: ["case_of", "body-look", "option", [[1, "body-then"]], "body-else"], "body-look": X, "body-then": ["local", "main.body.b0"], "body-else": X,
});
sites("is not", " if x is not truth.1 then 7 else x", {
  body: ["case_of", "body-look", "truth", [[1, "body-else"]], "body-then"], "body-look": X, "body-else": X, "body-then": ["literal", "7"],
});
sites("case, all covered, contents by position", `
  case x
    option.1(v) -> v
    option.0(w) -> w`, {
  body: ["case_of", "body-look", "option", [[1, "body-1"], [0, "body-0"]], null], "body-look": X,
  "body-1": ["local", "main.body.b0"], "body-0": ["local", "main.body.b1"],
});
sites("brackets build, no brackets look up", " <truth.1, truth.1(<>), <>, length(x)>", {
  body: ["tuple", ["body-0", "body-1", "body-2", "body-3"]], "body-0": ["literal", "truth.1"],
  "body-1": ["case", "truth", 1, "body-1-in"], "body-1-in": ["tuple", []], "body-2": ["tuple", []],
  "body-3": ["length", "body-3-of"], "body-3-of": X,
});
sites("from the left; a name takes one operand", " a:x + b:x + c:x[0]", { body: ["prim", "add", ["body-left", "c"]], "body-left": ["prim", "add", ["a", "b"]], a: X, b: X,
  c: ["get", "c-of", "c-at"], "c-of": X, "c-at": ["literal", "0"] });
sites("one site for two equal operands of one name", " s:(x + 1) + s:(x + 1)", { body: ["prim", "add", ["s", "s"]], s: ["prim", "add", ["s-left", "s-right"]], "s-left": X, "s-right": ["literal", "1"] });
sites("one site for two equal lets", " (let v = x; v) + (let v = x; v)", { body: ["prim", "add", ["v", "v"]], v: ["let", "v-is", "body-left"], "v-is": X, "body-left": ["local", "main.v"] });
sites("a named guard counts, and a bracketed rest goes on counting", "\n  g:if x = 0 then x\n  (if x = 1 then x; x)", {
  g: ["case_of", "g-look", "order", [[1, "g-then"]], "body-if2"], "g-look": ["prim", "compare", ["g-look-left", "g-look-right"]], "g-look-left": X, "g-look-right": ["literal", "0"], "g-then": X,
  "body-if2": ["case_of", "body-if2-look", "order", [[1, "body-if2-then"]], "body"], "body-if2-look": ["prim", "compare", ["body-if2-look-left", "body-if2-look-right"]],
  "body-if2-look-left": X, "body-if2-look-right": ["literal", "1"], "body-if2-then": X, body: X });
sites("names in full", " s:if x is option.1 then 's.b0' else x", { s: ["case_of", "s-look", "option", [[1, "s-then"]], "s-else"], "s-look": X, "s-then": ["local", "main.s.b0"], "s-else": X });
sites("case x of leaf, only else; semicolons", " case x of truth; truth.1(v) -> v; else -> 'x'", { body: ["case_of", "body-look", "truth", [[1, "body-1"]], "body-else"], "body-look": X, "body-1": ["local", "main.body.b0"], "body-else": X });
same("* binds before +, edition 4", `edition 4\nmain(x) = x + x*x + shl(x, x)${END}`, "main", { parameters: ["x"], root: "body", sites: {
  body: ["prim", "add", ["body-left", "body-right"]], "body-left": ["prim", "add", ["body-left-left", "body-left-right"]], "body-left-left": X,
  "body-left-right": ["prim", "mul", ["body-left-right-left", "body-left-right-right"]], "body-left-right-left": X, "body-left-right-right": X,
  "body-right": ["prim", "shl", ["body-right-left", "body-right-right"]], "body-right-left": X, "body-right-right": X } });
test("edition 4 has its profile", () => assert.strictEqual(read(`edition 4\nmain(x) = x*x${END}`).doc.context.descriptors.profile, "a4-pair"));
same("rules", `main(x) = last(x, x)\nlast(option.0, old) = old\nlast(option.1(v), old) = v${END}`, "last", { parameters: ["p1", "p2"], rules: [
  { patterns: [["con", "option", 0, []], ["var", "old"]], body: "rule-0" }, { patterns: [["con", "option", 1, [["var", "v"]]], ["var", "old"]], body: "rule-1" }],
  sites: { "rule-0": ["local", "last.r0.old"], "rule-1": ["local", "last.r1.v"] } });
same("rules with a header", `rules f(a)\nf(v) = found:v\nmain(x) = f(x)${END}`, "f", { parameters: ["a"], rules: [{ patterns: [["var", "v"]], body: "found" }], sites: { found: ["local", "f.r0.v"] } });
test("lines of rules may stand anywhere; a header names the parameters", () => {
  const { doc, raw } = read(`f(option.1) = 1\nmain(x) = f(x)\nf(v) = (let 'v' = v; <v, 'r1.v'>)${END}`);
  assert.deepStrictEqual(Object.keys(doc.program.definitions), ["f", "main"]);
  assert(raw.includes('"v":["let","v-is","rule-1"],"v-is":["local","f.r1.v"],"rule-1":["tuple",["rule-1-0","rule-1-1"]],"rule-1-0":["local","f.v"],"rule-1-1":["local","f.r1.v"]'), raw);
});
sites("else if, each else below the first if", `
  if x = 0 then x
  else if x = 1 then x
  else x`, {
  body: ["case_of", "body-look", "order", [[1, "body-then"]], "body-else"], "body-look": ["prim", "compare", ["body-look-left", "body-look-right"]],
  "body-look-left": X, "body-look-right": ["literal", "0"], "body-then": X,
  "body-else": ["case_of", "body-else-look", "order", [[1, "body-else-then"]], "body-else-else"], "body-else-look": ["prim", "compare", ["body-else-look-left", "body-else-look-right"]],
  "body-else-look-left": X, "body-else-look-right": ["literal", "1"], "body-else-then": X, "body-else-else": X,
});
same("order of", `main(x) = <a:x, 'b c':x, x>\norder of main(): 'b c' 'body-2' body a${END}`, "main", { parameters: ["x"], root: "body", sites: {
  "b c": X, "body-2": X, body: ["tuple", ["a", "b c", "body-2"]], a: X } });
test("pool: constants, order, binary, sharing", () => {
  const { raw } = read(`main(x) = <2, row, 6, 3>\nrow = <three, six, <>>\nsix = 0b110\nthree = 3\nleafy = leaf.1(row)\nchoice leaf 2\ninput <3, 9>\ngrant 1 1`);
  assert(raw.includes('"pool":{"row":["tuple",["three","six","<>"]],"six":["natural",3,"011"],"three":3,"leafy":["case","leaf",2,1,"row"],"<>":["tuple",[]],"2":2,"9":9,"<3, 9>":["tuple",["three","9"]]}'), raw);
  assert(raw.includes('"declarations":[["leaf",2]]'), raw);
});
test("numbers of any size", () => {
  const big = "123456789012345678901234567890";
  const { doc } = L.read(`main(x) = x\ninput ${big}\ngrant ${big} 0`);
  assert.strictEqual(doc.pool[big], BigInt(big));
  assert.strictEqual(L.raw(doc.grant), `{"W":${big},"C":0}`);
});
test("entry, start, select", () => {
  const { doc } = read(`entry go\nstart long 'sum 4'\nselect go 'body-left' 2\ngo(x) = x + x${END}`);
  assert.deepStrictEqual([doc.batch, doc.start, doc.program.entry, doc.selection], ["long", "sum 4", "go", ["go", "body-left", 2]]);
});
test("line words are names elsewhere, blanks and CRLF don't count", () => {
  assert.strictEqual(read(`main(input) =   (input)${END}`).raw, read(`main(input) = input${END}\n`.replace(/\n/g, "\r\n")).raw);
});
test("a name such as __proto__ is a name", () => assert(read(`main(__proto__) = __proto__${END}`).raw.includes('"parameters":["__proto__"]')));

test("no lines around: only the program", () => assert.strictEqual(read("two = 2\nmain(x) = two\nbuiltin two").raw,
  '{"program":{"entry":"main","definitions":{"main":{"parameters":["x"],"root":"body","sites":{"body":["literal","two"]}}}},"declarations":[],"builtin_pool":["two"],"pool":{"two":2}}'));
test("orders of members", () => assert.strictEqual(read("main(x) = x\norder of definitions: root sites parameters\norder of program: definitions entry\norder of document: pool program declarations builtin_pool").raw,
  '{"pool":{},"program":{"definitions":{"main":{"root":"body","sites":{"body":["local","main.x"]},"parameters":["x"]}},"entry":"main"},"declarations":[],"builtin_pool":[]}'));
test("labels are written out", () => assert(read("main(x) = <x, 'a b'.0>\nn = 5\nt = <'a b'.0(n), n>\nchoice 'a b' 1\ninput <t>\ngrant 1 1").raw.includes(`"pool":{"n":5,"t":["tuple",["'a b'.0(5)","n"]],"'a b'.0(5)":["case","a b",1,0,"n"],"<>":["tuple",[]],"'a b'.0":["case","a b",1,0,"<>"],"<<'a b'.0(5), 5>>":["tuple",["t"]]}`)));

// ---------------------------------------------------------------- refusals
const main = (body) => `main(x) =${body}${END}`;
// 1. signs, before all else, from the top
refused(2, "hidden sign, U+200B", "main(x) = )\n# a\u200b\n§");
refused(1, "hidden sign, U+0009", "main(x) = § \t");
refused(1, "hidden sign, U+FEFF", "\ufeffmain(x) = x");
refused(1, "hidden sign, U+3164", "# \u3164");
refused(3, "the sign − has no meaning", "main(x) = )\n\n x − 1");
refused(1, "the sign ' has no", main(" 'x"));
refused(1, "the sign . has no", main(" x + 1.5"));
refused(1, "zero too many", main(" 007"));
refused(1, "zero too many", "a = 0b011");
refused(1, "zero too many", main(" truth.01"));
refused(1, "no backslash", main(" 'a\\b'"));
// 2. form
refused(1, "found -", main(" -3"));
refused(1, "found 0b110", main(" 0b110"));
refused(2, "+ beside - needs parentheses", main(" x + 1\n  - x"));
refused(1, "expected 3 or 4", `edition 5\nmain(x) = x${END}`);
refused(2, "this if has no else", main("\n  if x = 0 then 1"));
refused(4, "wrong place, column 3", main("\n  if x = 0 then\n    if x = 1 then 2\n  3"));
refused(1, "this if has no else", main(" <if x = 0 then 1, 2>"));
refused(2, "this let has no line", main("\n  let a =\n    1"));
refused(3, "this else would belong", main("\n  if x = 0 then 1\n   else 2"));
refused(3, "nothing goes on", main("\n  x\n  else 2"));
refused(3, "wrong place, column 4", main("\n  let a = 1\n   a"));
refused(3, "nothing goes on", main("\n  x\n  x"));
refused(1, "expected an expression", "main(x) =\ninput 1\ngrant 1 1");
refused(3, "further right than column 3", main("\n  let a =\n  1\n  a"));
refused(3, "found -", main("\n  let a = x\n  - 1\n  a"));
refused(4, "further right", main("\n  case x\n    truth.1 -> case x\n    truth.0 -> 1\n    truth.1 -> 2"));
refused(2, "a ; can't end", main("\n  let a = if x = 5 then 1; 2; a + 10"));
refused(1, "if right after then", main(" if x > 1 then if x > 9 then 1 else 3"));
refused(1, "if right after then", main(" if x > 1 then q:if x > 9 then 1 else 3"));
refused(1, "expected an expression, found if", main(" 1 + if x = 0 then 1 else 2"));
refused(2, "expected then, found <", main("\n  if 1 < x < 2 then 1 else 2"));
refused(2, "expected then, found (", main("\n  if x is option.1 (v) then 1 else 2"));
refused(3, "nothing goes on", "main(x) = main\n\n  (x)");
refused(1, "one name at most", main(" a:(b:x)"));
refused(1, "one name at most", main(" a:(let b = x; b)"));
refused(2, "x stands twice", "main(x) = x\nf(x, x) = 1");
refused(3, "isn't one by rules", `f(x) = x\nmain(x) = x\nf(x) = 1${END}`);
refused(3, "f takes 2, not 1", `main(x) = x\nf(option.1, y) = y\nf(x) = 1${END}`);
refused(4, "a line input already", "main(x) = y\ninput 1\ngrant 1 1\ninput 2");
refused(2, "input is written without =", "main(x) = x\ninput = 5");
refused(1, "expected a definition", "let(x) = 1");
refused(1, "found length", "main(length) = 1");
refused(1, "compare takes two", main(" compare(x)"));
refused(1, "needs a parameter", "f() = 1");
refused(1, "asks about option", main(" case x; option.1 -> 1; truth.1 -> 2"));
refused(1, "begins in column 1", " main(x) = x");
refused(1, "too deep", main(` ${"(".repeat(100000)}1${")".repeat(100000)}`));
refused(1, "too deep", main(` 1${" + 1".repeat(100000)}`));
// 3. constants, before the definitions
refused(3, "same value as a", `main(x) = y\na = 5\nb = 5${END}`);
refused(2, "no constant q", `main(x) = y\na = <q>${END}`);
refused(1, "no choice leaf", `a = leaf.0\nmain(x) = x${END}`);
refused(1, "contains itself", `a = <b>\nb = <a>\nmain(x) = x${END}`);
// 4. definitions
refused(1, "nothing here has the name y", main(" y"));
refused(1, "nothing here has the name yes", `main(x) = 'yes'\nyes = 1${END}`);
refused(1, "yes means two things", `main(yes) = yes\nyes = truth.1${END}`);
refused(1, "no constant 9", main(" <const '9', 9>"));
refused(1, "no definition f", main(" f(y)"));
refused(1, "main takes 1, not 0", main(" main()"));
refused(2, "no choice leaf", main("\n  leaf.0"));
refused(1, "truth has 2 cases", main(" truth.2"));
refused(2, "* came with edition 4", main("\n  y*x"));
refused(1, "can't be an operand", main(" (if y = 0 then 1 else 2) + 1"));
refused(1, "can't be an operand", main(" length(let a = 1; case x of truth; else -> 1)"));
refused(3, "x is taken", main("\n  let a = 1\n  let x = y\n  a"));
refused(2, "nothing here has the name y", "main(x) = x\nf(option.1(v)) = (let v = y; v)");
refused(2, "v means something here", "main(x) = x\nf(option.1(v)) = (let v = 1; v)");
refused(1, "x means something here", main(" if x is option.1(x) then 1 else 2"));
refused(3, "body is taken", main("\n  let body = 1\n  x"));
refused(1, "can't be a name here", main(" 'a.b':x"));
refused(1, "can't be a name here", main(" entry:x"));
refused(1, "more than 400", main(` ${"<".repeat(200)}1${">".repeat(200)}`));
refused(2, "nothing here has the name z", "main(x) =\n  if x != 1 then y else z\nf(x) = 1");
// 5. the lines around
refused(3, "the program begins with main", "f(x) = x\n\nmain(x, y) = x\ngrant 1 1");
refused(1, "no definition main", "\n\nf(x) = 1");
refused(1, "no definition main", "");
refused(2, "no definition go", "main(x) = 1\nentry go");
refused(1, "no constant k", "\nmain(x) = 1\nbuiltin k\ninput 1");
refused(1, "no line grant", "\nmain(x) = 1\ninput foo.1");
refused(3, "no choice foo", "main(x) = 1\ngrant 1 1\ninput foo.1");
refused(2, "each member once", "main(x) = 1\norder of main(): body body");

const doubled = "main(x) = a59\n" + Array.from({ length: 60 }, (_, i) => `a${i} = <${i ? `a${i - 1}, a${i - 1}` : "0, 0"}>`).join("\n");
test("a constant may be longer than anyone could write", () => assert(read(doubled).raw.includes('"a59":["tuple",["a58","a58"]]')));
refused(62, "too long to be written out", `${doubled}\n\ninput <a59>\ngrant 1 1`.replace("\n\n", "\n"));

console.log(process.exitCode ? "some tests FAILED" : `all ${ran} tests passed`);
