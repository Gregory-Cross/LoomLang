#!/usr/bin/env python3
"""Ten faults in the definitions of the later operations, and two about MEND.patch; which check notices each?

    faults.py COPY [NUMBER...]     COPY is a built copy of the repository, under git, that may be spoiled

After a planted fault the checks of reference/lean/E4/README.md run in turn. If the build passes, all the others run too, and page.py."""
import os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOP = Path(sys.argv[1]).resolve()
E4 = TOP / "reference/lean/E4"
FAULTS = {
    1: ("the least construction of a refused division is said to be 4, true but weaker", "LoomE4/Price.lean", "lo := if b = 1 then a + 4 else 5", "lo := if b = 1 then a + 4 else 4"),
    2: ("a division compares its divisor from the lowest digit up", "LoomE4/Digits.lean", "⟨true, b - 1, 0, .compare⟩] ++", "⟨true, 0, b - 1, .compare⟩] ++"),
    3: ("shl tests for zero only if x is 0, not if it has one digit", "LoomE4/Digits.lean", "if bits x = 1 then [⟨false, 0, 0, .zeroTest⟩]", "if x = 0 then [⟨false, 0, 0, .zeroTest⟩]"),
    4: ("a far right shift shows a size pass that reads nothing", "LoomE4/Digits.lean", "else ⟨none, some []⟩\n  | .mul", "else ⟨some [], some []⟩\n  | .mul"),
    5: ("the working space of shr counts the width of the amount too", "LoomE4/Price.lean", "work := a + b + R + 4 * bits (2 * (a + 2))", "work := a + b + R + 4 * bits (2 * (a + b + 2))"),
    6: ("a shift by zero hands on its operand, name included", "LoomE4/Names/Run.lean", "| .shl, .nat _ x, .nat _ y => .form (.nat (x <<< y))", "| .shl, .nat a x, .nat _ y => if y = 0 then .choose (.nat a x) else .form (.nat (x <<< y))"),
    7: ("a wrong kind in divmod costs the headers alone", "LoomE4/Price.lean", "| .divmod, x, y => (wrongQuote .divmodWrongKind x y, .none)", "| .divmod, x, y => (.known .divmodWrongKind (x.h + y.h) 0, .none)"),
    8: ("xor of equal widths may keep its leading digit, true but weaker", "LoomE4/Price.lean", "if a = b then max 1 (a - 1) else max a b\n\nborrow", "max a b\n\nborrow"),
    9: ("the reader exchanges the operands of shr", "LoomE4/Decode.lean", "    return .prim s op left (← if l == r then pure left else expr cx d scope r)", "    let right ← if l == r then pure left else expr cx d scope r\n    return if op = .shr then .prim s op right left else .prim s op left right"),
    10: ("a program with a division no longer asks for the standing zero", "LoomE4/Names/Invariant.lean", "| .divmod => [.nat 0]", "| .divmod => []"),
    11: ("MEND: a statement whose name starts with eq_ gets a condition that every use fills in by itself", "LoomE4/Digits.lean", "theorem eq_of_digits {n m : Nat} (w : bits n = bits m) (h : ∀ i, i < bits n → n.testBit i = m.testBit i) : n = m", "theorem eq_of_digits {n m : Nat} (w : bits n = bits m) (h : ∀ i, i < bits n → n.testBit i = m.testBit i) (_ : n + 0 = n := rfl) : n = m"),
    12: ("MEND: the same with another name", "LoomE4/Digits.lean", "theorem testBit_above {n i : Nat} (h : bits n ≤ i)", "theorem testBit_above {n i : Nat} (h : bits n ≤ i) (_ : n + 0 = n := rfl)"),
}


def run(*args):
    p = subprocess.run(args, cwd=E4, capture_output=True, text=True, encoding="utf-8", env={**os.environ, "LEAN_NUM_THREADS": "1"})
    return p.returncode, (p.stdout + p.stderr).strip().split("\n")


def said(lines):
    return next((l for l in lines if "error:" in l and "build failed" not in l), None) or next((l for l in lines if l.startswith("  ")), lines[-1])


for n in map(int, sys.argv[2:]) if len(sys.argv) > 2 else FAULTS:
    title, *edits = FAULTS[n]
    began = time.time()
    subprocess.run(["git", "checkout", "-q", "--", "."], cwd=TOP, check=True)
    for f, a, b in zip(edits[::3], edits[1::3], edits[2::3]):
        p = E4 / f
        t = p.read_bytes().decode()
        assert t.count(a) == 1, (n, f, t.count(a))
        p.write_bytes(t.replace(a, b).encode())
    seen = []
    code, out = run(sys.executable, "-B", "checks/build.py")
    if code: seen.append(("build", said(out)))
    if not code or "passed" in out[0]:
        for c in ("quotes", "compare", "later", "edition3"):
            code, out = run(sys.executable, "-B", f"checks/{c}.py")
            if code: seen.append((c, said(out)))
        code, out = run("lake", "env", "lean", "checks/Statements.lean")
        if code: seen.append(("Statements", said(out)))
        code, out = run("lake", "env", "lean", "--run", str(HERE / "events.lean"))
        (TOP / "events.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
        p = subprocess.run([sys.executable, "-B", str(HERE / "page.py"), str(TOP / "events.txt")], capture_output=True, text=True)
        (TOP / "events.txt").unlink()
        if p.returncode: seen.append(("page.py, mine", p.stdout.strip().split("\n")[-1][:90]))
    print(f"{n:2} {'NOT NOTICED' if not [s for s in seen if 'mine' not in s[0]] else 'noticed'}: {title} ({time.time() - began:.0f} s)")
    for c, s in seen: print(f"     {c}: {s.strip()[:220]}")
    sys.stdout.flush()
subprocess.run(["git", "checkout", "-q", "--", "."], cwd=TOP, check=True)
