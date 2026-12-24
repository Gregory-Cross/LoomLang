#!/usr/bin/env python3
"""TOOL=folder of loomtext.py EVALUATOR=evaluator [READER=reader/cli.js] python3 misread.py
Texts that a person could misread. For each: the input, and what the eye reads, written down before the run. 'refused' always counts as good."""
import json, os, subprocess, sys, tempfile
sys.dont_write_bytecode = True; sys.path.insert(0, os.environ["TOOL"])
import loomtext as L
E4 = "edition 4\n"
T = [  # name, text, input, what the eye reads (a result as the evaluator prints it; None = only a refusal is good)
 ("1 a product below a sum", E4+"main(x) =\n  let a = x + 1\n          * 2\n  a\n", "5", "12"),
 ("2 a sum below an if", "main(x) =\n  let a = if x = 5 then 1 else 2\n          + 10\n  a\n", "5", "11"),
 ("3 a sum below the last arm", "main(x) =\n  case x\n    truth.0 -> 1\n    truth.1 -> 2\n    + 10\n", "truth.0", "11"),
 ("4 spaces against the rule", E4+"main(x) = x+1 * 2\n", "5", "7"),
 ("5 three in a row, minus", "main(x) = x - 3 - 1\n", "5", "1"),
 ("6 minus then plus", "main(x) = 3 - x + 2\n", "5", "0"),
 ("7 minus before a sum", "main(x) = 9 - x + 2\n", "5", "6"),
 ("8 else below the outer if", "main(x) =\n  if x > 1 then\n    if x > 9 then 1\n  else 2\n", "5", None),
 ("9 the rest further right", "main(x) =\n  if x = 0 then 1\n    x + 1\n", "5", None),
 ("10 else behind a remark", "main(x) =\n  if x = 5 then 2 # else 3\n  4\n", "5", "2"),
 ("11 one name twice in a rule", "same(option.1(v), option.1(v)) = truth.1\nmain(x) = same(x[0], x[1])\n", "<option.1(1), option.1(2)>", "option.0(⟨⟩)"),
 ("12 a chain of comparisons", "main(x) =\n  if 1 < x < 3 then 1 else 2\n", "5", "2"),
 ("13 below nothing", "main(x) = -1\n", "5", None),
 ("14 a let in one branch, used after", "main(x) =\n  if x = 5 then\n    let a = 1\n    a\n  a\n", "5", None),
 ("15 the content in the else", "main(x) =\n  if x is option.1(v) then 1 else v\n", "option.0", None),
 ("16 capitals", "main(N) =\n  let n = N + 1\n  n + N\n", "5", "11"),
 ("17 letter O and 0", "main(x) =\n  let O = 7\n  0 + x\n", "5", "5"),
 ("18 Cyrillic in quotes", "main(x) =\n  let '\u0445' = 1\n  '\u0445'\n", "5", None),
 ("19 digits of another script", "main(x) = x + \uff13\n", "5", "8"),
 ("20 a tab for the blanks", "main(x) =\n\tlet a = 1\n        a + x\n", "5", "6"),
 ("21 arms of an inner case in one line", "main(x) =\n  case x[0]\n    truth.0 -> case x[1]; truth.0 -> 1; truth.1 -> 2\n    truth.1 -> 3\n", "<truth.0, truth.1>", "2"),
 ("22 let twice, inner part", "main(x) =\n  let a = 1\n  if x = 5 then\n    let a = 2\n    a\n  a\n", "5", "2"),
 ("23 a constant hidden by a content", "v = 3\nmain(x) =\n  if x is option.1(v) then v else 0\n", "option.1(9)", None),
 ("24 number with blanks", "main(x) = x + 1 000\n", "5", None),
 ("25 greater inside a tuple", "main(x) = <x > 3>\n", "5", None),
 ("26 a case on the left without content", "f(option.1) = 1\nf(option.0) = 0\nmain(x) = f(x)\n", "option.1(4)", None),
 ("27 a sum below a then", "main(x) =\n  if x = 5 then 1\n    + 10\n  2\n", "5", "11"),
 ("28 a line below brackets", "f(a, b) = a\nmain(x) = f(x,\n  1) + 2\n", "5", "7"),
 ("29 else of a guard inside let", "main(x) =\n  let a = if x = 5 then 1\n          else 2\n  a\n", "5", "1"),
 ("30 a product below a call", E4+"f(a) = a\nmain(x) = f(x + 1\n         * 2)\n", "5", "7 or 12"),
 ("31 a sum below an else", "main(x) =\n  if x = 5 then 1\n  else 2\n  + 10\n", "5", "11"),
 ("32 a sum below an arm, further right", "main(x) =\n  case x\n    truth.0 -> 1\n    truth.1 -> 2\n        + 10\n", "truth.0", "1"),
 ("33 a sum below an else, in its column", E4+"main(x) =\n  let a = if x = 5 then x else x\n                             + 1\n  a\n", "5", "5"),
]
def ev(doc):
    b = L.raw(doc).encode(); p = subprocess.run([os.environ["EVALUATOR"], doc["batch"]+"/"+doc["start"], "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True)
    if p.returncode or not p.stdout: return "EVALUATOR " + p.stderr.decode()[:100]
    z = json.loads(p.stdout.splitlines()[-1]); z = z.get("projection", z); r = z.get("result", z)
    return r if isinstance(r, str) else json.dumps(r, ensure_ascii=False)[:140]
good = 0; bad = []
for name, text, inp, eye in T:
    text += f"\ninput {inp}\ngrant 90000 9000\n"
    try: doc = L.Program(text).doc; got = ev(doc)
    except L.Refused as e: doc, got = None, "refused: " + str(e)
    other = ""
    if os.environ.get("READER"):
        with tempfile.NamedTemporaryFile("w", suffix=".loom", encoding="utf-8", delete=False) as f: f.write(text)
        p = subprocess.run(["node", os.environ["READER"], f.name], capture_output=True, text=True, encoding="utf-8"); os.unlink(f.name)
        said = json.loads(p.stdout)
        same = "refused" in said and doc is None and said["line"] == int(got.split("line ")[1].split(":")[0]) or doc is not None and said.get("doc") == L.raw(doc)
        other = " | second reader " + ("the same" if same else "OTHERWISE " + str(said)[:120])
    print(f"{name:42} eye {str(eye):8} tool {got}{other}")
