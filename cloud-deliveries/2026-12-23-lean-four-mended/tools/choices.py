#!/usr/bin/env python3
"""The owner's open choices, each planted as another answer in a built copy; what no longer builds, and which stored answers differ.

    choices.py COPY [NAME...]     COPY is a built copy of the repository, under git, that may be spoiled"""
import os, re, subprocess, sys, time
from pathlib import Path

TOP = Path(sys.argv[1]).resolve()
E4 = TOP / "reference/lean/E4"
P, R = "LoomE4/Price.lean", "LoomE4/Names/Run.lean"
CHOICES = {
    "bit-steps": ("and, or, xor at 2(m+1) steps", P, "def bitSteps (R : Nat) : Nat := R + 1", "def bitSteps (m : Nat) : Nat := 2 * (m + 1)",
                  P, "{ row := .andNatural, work := a + b + R + 4 * pw a b + bitSteps R,", "{ row := .andNatural, work := a + b + R + 4 * pw a b + bitSteps (max a b),"),
    "order": ("the remainder takes its number before the quotient", R, "    let a := R.form m (.nat q)\n    let b := R.form a.2 (.nat r)\n    let c := R.form b.2 (.tuple [a.1, b.1])",
              "    let b := R.form m (.nat r)\n    let a := R.form b.2 (.nat q)\n    let c := R.form a.2 (.tuple [a.1, b.1])",
              R, "[(.nat q, a), (.nat r, b), (.tuple [a, b], c)]", "[(.nat r, b), (.nat q, a), (.tuple [a, b], c)]"),
    "sharper": ("a refused division shows from max(5, a-b+4) on", P, "lo := if b = 1 then a + 4 else 5", "lo := if b = 1 then a + 4 else max 5 (a - b + 4)"),
    "short": ("a short division at half its steps", P, "(a + b + (a + 4) + 8 * pw a b + 2 * (a + 4)) (a + 4)", "(a + b + (a + 4) + 8 * pw a b + (a + 4)) (a + 4)"),
}


def run(*args):
    p = subprocess.run(args, cwd=E4, capture_output=True, text=True, encoding="utf-8", env={**os.environ, "LEAN_NUM_THREADS": "1"})
    return p.returncode, p.stdout + p.stderr


def around(file, line):
    """The declaration in which a line stands."""
    text = (E4 / file).read_text(encoding="utf-8").split("\n")[:int(line)]
    for l in reversed(text):
        m = re.match(r"(theorem|def|example|partial def|unsafe def|@\[\w+\] theorem)\b ?([\w.']*)", l)
        if m: return f"{m[1]} {m[2]}".strip() + (f" ({text[-1].strip()[:60]})" if m[1] == "example" else "")
    return "?"


for name in sys.argv[2:] or CHOICES:
    title, *edits = CHOICES[name]
    began = time.time()
    subprocess.run(["git", "checkout", "-q", "--", "."], cwd=TOP, check=True)
    for f, a, b in zip(edits[::3], edits[1::3], edits[2::3]):
        t = (E4 / f).read_bytes().decode()
        assert t.count(a) == 1, (name, f, t.count(a))
        (E4 / f).write_bytes(t.replace(a, b).encode())
    code, out = run("lake", "build")
    broken = sorted({(m[1], around(m[1], m[2])) for m in re.finditer(r"error: (LoomE4/[\w/]+\.lean):(\d+):", out)})
    print(f"{name}: {title}\n  build {'fails' if code else 'passes'}" + "".join(f"\n    {f}: {d}" for f, d in broken))
    if run("lake", "build", "e4run")[0]: print("  e4run doesn't build")
    else:
        for c in ("compare", "later"):
            code, out = run(sys.executable, "-B", f"checks/{c}.py")
            print(f"  {c}: " + ("passes" if not code else next((l for l in out.split("\n") if re.search(r"documents, \d+ (with a )?difference", l)), out[-200:])))
    if not broken:
        code, out = run("lake", "env", "lean", "checks/Statements.lean")
        print("  Statements: " + ("passes" if not code else out.strip()[:300]))
    print(f"  ({time.time() - began:.0f} s)", flush=True)
subprocess.run(["git", "checkout", "-q", "--", "."], cwd=TOP, check=True)
