#!/usr/bin/env python3
"""Twelve faults, each in a copy of its own, and what every one of the nine checks says to it.

    twelve.py TREE PAGES [NUMBER...]      TREE: the repository with E4 built. PAGES: a copy that has the page of edition 4 and its test set

A check that needs the program e4run runs the one that the faulty copy builds. If that doesn't build, the check says "no program"."""
import os, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TREE, PAGES = (Path(a).resolve() for a in sys.argv[1:3])
PAGE = "compiler/m2/editions/E4"
E4 = "reference/lean/E4/"
F = [
    ("decision 1: and, or, xor pay R steps", E4 + "LoomE4/Price.lean", "Nat := R + 1", "Nat := R"),
    ("decision 2: the remainder is formed before the quotient", E4 + "LoomE4/Names/Run.lean",
     "    let a := R.form m (.nat q)\n    let b := R.form a.2 (.nat r)\n    let c := R.form b.2 (.tuple", "    let b := R.form m (.nat r)\n    let a := R.form b.2 (.nat q)\n    let c := R.form a.2 (.tuple"),
    ("decision 3: a division without room is said to be refused", E4 + "OPERATIONS.md", "the hold is released and the run is incomplete, as", "the hold is released and the run is refused, as"),
    ("decision 4: the lower end of a refused division is one too low", E4 + "LoomE4/Price.lean", "else max 5 (a - b + 4), hi", "else max 5 (a - b + 3), hi"),
    ("decision 5: a short division pays its steps twice", E4 + "LoomE4/Price.lean", "8 * pw a b + (a + 4)) (a + 4)", "8 * pw a b + 2 * (a + 4)) (a + 4)"),
    ("the steps of a short division begin one place too high", E4 + "LoomE4/Steps.lean", "(List.range a).reverse.map .remainder ++", "(List.range (a + 1)).reverse.map .remainder ++"),
    ("a path of Windows is cut one sign too far", E4 + "Borrow.lean", "((path.drop root.length).dropWhile fun c => c == '/' || c == '\\\\').toString", "(path.drop (root.length + 1)).toString"),
    ("a theorem says less, its proof still fits", E4 + "LoomE4/DivisionRange.lean", "(¬ (a = 3 ∧ b = 2) → ∃", "(¬ (a = 3 ∧ (b = 2 ∨ b = 3)) → ∃"),
    ("one stored price is one less", E4 + "checks/later-expected.jsonl", None, lambda t: t.replace('"row":"divmod.short","price":[63,7]', '"row":"divmod.short","price":[62,7]', 1)),
    ("the descriptor of edition 4 gets a line feed", PAGE + "/descriptor.json", None, lambda t: t + "\n"),
    ("edition 3 gets a program, and an old document changes with it", "reference/lean/E3/checks/programs.jsonl", None,
     lambda t: t.replace('"build":"B"', '"build":"C"', 1) + t.split("\n")[2].replace('"start":"Sum"', '"start":"Again"') + "\n"),
    ("a borrowed lemma arrives under another name", E4 + "LoomE4/Refused.lean", 'borrow "E3/LoomE3/Refused.lean"', 'borrow "E3/LoomE3/Refused.lean" reading "theorem Behaves.one_construction_less" as "theorem Behaves.one_construction_fewer"'),
]


def one(i):
    title, file, old, new = F[i]
    began = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for f in ("reference/lean", "compiler/m2/editions/E3", "docs/spec/evaluator"):
            shutil.copytree(TREE / f, tmp / f)
        shutil.copytree(PAGES / PAGE, tmp / PAGE)
        (tmp / "reference/ocaml").mkdir()
        shutil.copy(TREE / "reference/ocaml/PROGRAM-INPUT.md", tmp / "reference/ocaml")
        text = (tmp / file).read_text(encoding="utf-8")
        assert old is None or text.count(old) == 1, title
        changed = new(text) if callable(new) else text.replace(old, new)
        assert changed != text, title
        (tmp / file).write_bytes(changed.encode("utf-8"))
        here = tmp / "reference/lean/E4"

        def run(*a):
            p = subprocess.run(a, cwd=here, capture_output=True, text=True, encoding="utf-8", env={**os.environ, "LEAN_NUM_THREADS": "1"})
            return p.returncode, (p.stdout + p.stderr).strip()
        py = lambda n: run(sys.executable, "-B", f"checks/{n}.py")
        says = {n: py(n) for n in ("quotes", "pins", "edition3", "build")}
        built = run("lake", "build", "e4run")[0] == 0
        for n in ("compare", "later", "testset"):
            says[n] = py(n) if built else (None, "")
        whole = run("lake", "build", "LoomE4", "@loomE3/LoomE3")[0] == 0
        for n in ("Statements", "Beside"):
            says[n] = run("lake", "env", "lean", f"checks/{n}.lean") if whole else (None, "")
        seen = [n for n, (c, _) in says.items() if c]
        quiet = [n for n, (c, _) in says.items() if c == 0]
        dark = [n for n, (c, _) in says.items() if c is None]
        first = next((l.strip() for n in seen for l in says[n][1].split("\n") if any(w in l for w in ("error:", "not in", "pinned", ": Lean", ": different"))), "")
        return i, title, seen, quiet, dark, first[:200].replace(str(tmp), ""), time.time() - began


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    todo = [int(a) - 1 for a in sys.argv[3:]] or range(len(F))
    good = 0
    with ThreadPoolExecutor(3) as pool:
        for i, title, seen, quiet, dark, first, t in pool.map(one, todo):
            good += bool(seen)
            print(f"{i + 1}. {title} ({t:.0f} s)\n   notice it: {', '.join(seen) or 'NONE'}\n   pass: {', '.join(quiet) or 'none'}" + (f"\n   couldn't run, since it doesn't build: {', '.join(dark)}" if dark else "") + f"\n   {first}", flush=True)
    print(f"noticed: {good} of {len(todo)}")
