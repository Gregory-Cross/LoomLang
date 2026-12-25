#!/usr/bin/env python3
"""Are questions handed on to the programs as they were written? python3 -B examples/run_test.py     Needs no evaluator; a second. Exit 1 if not.

A fault in run.py or in 23's from_solver.py changes the question, and then a right program answers `shown` to another one. The shelf's own inputs don't show
it: none of them has a row with >, or a clause of more than three. The answers here were worked out by hand. And the two formulas `always enough` on the pages
of 09 and 13 must be those of the theorems, as reference/lean/E3-shelf/checks/Audit.lean writes them."""
import importlib.util, re, sys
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
print(f"{len(bad)} wrong"); sys.exit(bool(bad))
