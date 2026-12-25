#!/usr/bin/env python3
"""Are questions handed on to the programs as they were written? python3 -B examples/run_test.py     Needs no evaluator; a second. Exit 1 if not.

A fault in run.py or in 23's from_solver.py changes the question, and then a right program answers `shown` to another one. The shelf's own inputs don't show
it: none of them has a row with >, or a clause of more than three. The answers here were worked out by hand. And the two formulas `always enough` on the pages
of 09 and 13 must be those of the theorems, as reference/lean/E3-shelf/checks/Audit.lean writes them.

The caps that run.py --cap prints are compared with the numbers that Lean's kernel works out in the two audits, and with what each question of the shelf paid."""
import importlib.util, json, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
bad = []


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def same(what, got, want):
    print("ok   " if got == want else "WRONG", what)
    if got != want: bad.append(what); print("      here", got, "\n      due ", want)


run, solver = load(HERE / "run.py"), load(HERE / "23-refutation/from_solver.py")


def row(sign):                                   # 2x SIGN 3, as program 24 gets it: the numbers of the row with signs, and the relation
    _, rows, relations, _ = run.adapt("inequalities", {"question": {"unknowns": 1, "rows": [[[2], sign, 3]], "claim": "solution"}, "evidence": {"point": [1]}})[0]
    return rows[0], relations[0]


plus, minus = (tuple(run.tag("signed", j, k) for k in (2, 3)) for j in (0, 1))
for sign, numbers, relation in (("<=", plus, 0), ("<", plus, 1), ("=", plus, 2), (">=", minus, 0), (">", minus, 1)):
    same(f"24: 2x {sign} 3", row(sign), (numbers, run.tag("relation", relation)))
clause = lambda c: run.adapt("refutation", {"question": {"clauses": [c]}, "evidence": {"steps": []}})[0][1][0]
same("23: x1 or not x2 or x3 or not x4", clause([1, -2, 3, -4]), (0b0101, 0b1010))
same("23: a clause of five in a file for solvers", solver.formula("c five\np cnf 5 2\n1 -2 3\n-4 5 0\n-1 0\n"), [[1, -2, 3, -4, 5], [-1]])
same("25: 3 - 2xy^2", run.adapt("squares", {"question": {"polynomial": [[3, [0, 0]], [-2, [1, 2]]]}, "evidence": {"squares": []}})[0][2], ((3, 0, (0, 0)), (0, 2, (1, 2))))
same("17: 110=1", run.adapt("bits", {"question": {"unknowns": 3, "equations": ["110=1"], "claim": "solution"}, "evidence": {"digits": "100"}})[0][1], (0b1011,))

audit = (HERE.parent / "reference/lean/E3-shelf/checks/Audit.lean").read_text(encoding="utf-8")
for n in ("09-shortest-walk", "13-code-distance"):
    page = (HERE / n / "README.md").read_text(encoding="utf-8")
    if "This is always enough" not in page: continue                 # the page may be without it
    proved = re.search(rf"How much is enough for {n[:2]}:.*?hW : k \* \((\d+) \* B \+ (\d+) \* bits \(4 \* B \+ 4\) \+ (\d+)\).*?hC : k \* \((\d+) \* B \+ (\d+)\)", audit, re.S)
    said = re.search(r"work: k · \((\d+)B \+ (\d+)q \+ (\d+)\)\n- construction: k · \((\d+)B \+ (\d+)\)", page)
    same(f"{n[:2]}: how much is always enough", said and said.groups(), proved and proved.groups())

# The caps. Each question here stands in an audit too, where Lean's kernel works its cap out; `decide` is the kernel's word.
audits = {e: (HERE.parent / f"reference/lean/{e}-shelf/checks/Audit.lean").read_text(encoding="utf-8") for e in ("E3", "E4")}
def kernel(e, start):
    m = re.search(re.escape(start) + r"[^\n]*? = ⟨(\d+), (\d+)⟩ := by decide", audits[e]); return m and (int(m[1]), int(m[2]))
def cap(name, kind, data): return run.cap(name, run.adapt(kind, data)[0])
first = lambda n: json.loads((HERE / n / "input-1.json").read_text(encoding="utf-8"))["data"]
d13 = {"question": {"d": 13, "claim": "plus", "x": 649, "y": 180}, "evidence": {"a0": 3, "period": [[3, 4, 1], [1, 3, 1], [2, 3, 1], [1, 4, 1], [3, 1, 6]]}}
four = {"question": {"clauses": [[1, 2], [-1, 2], [1, -2], [-1, -2]]}, "evidence": {"steps": [[[2], [0, 1]], [[], [4, 2, 3]]]}}
whole = {"question": {"polynomial": [[4, [2]], [4, [1]], [4, [0]]]}, "evidence": {"squares": [[1, [[2, [1]], [1, [0]]]], [3, [[1, [0]]]]]}}
same("09: the cap of its first question", cap("09-shortest-walk", "shortest", first("09-shortest-walk")), kernel("E3", "example : WalkAllowance.allowance 2 1 1 2"))
same("13: the cap of its first question", cap("13-code-distance", "code", first("13-code-distance")), kernel("E3", "example : CodeAllowance.allowance 3 1 3"))
same("10: the cap for d = 13", cap("10-pell-least-solution/edition-4", "pell", d13), kernel("E4", "example : LoomE4.PellCap.cap 13 649 180 0 3"))
same("23: the cap of the example on the page", cap("23-refutation", "refutation", four), kernel("E4", "example : LoomE4.RefuteCap.cap [(3, 0), (2, 1)"))
same("25: the cap of the example on the page", cap("25-never-negative", "squares", whole), kernel("E4", "example : LoomE4.SquaresCap.cap 2 5"))
d13["evidence"]["period"][2] = [2, 3]; same("10: a row of two numbers has no cap", cap("10-pell-least-solution/edition-4", "pell", d13), None)
short = first("09-shortest-walk"); short["evidence"]["S"].pop(); same("09: a list that is too short has no cap", cap("09-shortest-walk", "shortest", short), None)
large = {"question": {"polynomial": [[1, [2 ** 4001, 0]]]}, "evidence": {"squares": [[1, [[1, [2 ** 4000, 0]]]]]}}      # two variables, and a power of 1,205 digits, which run.py takes
try: line = run.cap_line("25-never-negative", "squares", {"data": large, "grant": {"W": 9, "C": 9}}, "large")
except ValueError as e: line = str(e)
same("25: a cap with too many digits to write is still a cap", bool(re.search(r"at most 2\^\d+ work and 2\^\d+ construction, .* more than run.py allows", line)), True)
rows, n = json.loads((HERE / "catalogue.json").read_text(encoding="utf-8")), 0
for row in rows:
    if row["name"] not in run.CAPS: continue
    for a in json.loads((HERE / row["name"] / "answers.json").read_text(encoding="utf-8")):
        x = json.loads((HERE / row["name"] / a["input"]).read_text(encoding="utf-8")); c = cap(row["name"], row["kind"], x["data"]); n += 1
        if not (c and all(p <= q for p, q in zip(a["paid"], c))): same(f"{row['name']} {a['input']}: paid {a['paid']}, not more than the cap", c, "at least that")
same("no question of the shelf paid more than its cap", n > 10, True)
for name in ("09-shortest-walk", "13-code-distance", "10-pell-least-solution/edition-4", "23-refutation", "25-never-negative"):      # the theorems it names must be there
    _, theorem, folder, _ = run.CAPS[name]; same(f"{name[:2]}: {theorem} stands in the list of the check", bool(re.search("(?m)^" + re.escape(theorem) + " ", (HERE.parent / f"reference/lean/{folder}/checks/fingerprints.txt").read_text(encoding="utf-8"))), True)
print(f"{len(bad)} wrong"); sys.exit(bool(bad))
