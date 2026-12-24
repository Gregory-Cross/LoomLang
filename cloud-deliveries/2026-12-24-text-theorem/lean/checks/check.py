"""python3 -B checks/check.py            build without a warning, then the audit, then the kernel once more over the compiled files
python3 -B checks/check.py --faults   six changes in copies, three in a text and three in the statement: which file stops the build?

Works in this folder, needs Lean 4.34.0 in the path and ../E3 beside it. A fault counts only if it is noticed in the file that is due."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re, shutil, subprocess, sys, tempfile

HERE = Path(__file__).resolve().parents[1]
MODULES = "Chars CText Assumed Source Right Model Real".split()

def run(folder, *command):
    p = subprocess.run(command, cwd=folder, capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout + p.stderr

def whole(folder):
    """None, or the first stage that stops and its first error."""
    for stage, command in (("build", ["lake", "build", "Text", "LoomE3.Decode"]), ("audit", ["lake", "env", "lean", "checks/Audit.lean"])):
        code, out = run(folder, *command)
        if code or "warning" in out:
            wrong = re.search(r"(?:error|warning): (\S+?\.lean):(\d+):\d+: (.*)", out) or re.search(r"(\S+?\.lean):(\d+):\d+: (?:error|warning)[^:]*: (.*)", out)
            return (stage, *wrong.groups()) if wrong else (stage, "?", "0", out[-300:])
    return None

line = lambda i: f"if(!a1_step(r,&f,{i})) goto stop;\n"
TEXT, REAL, RIGHT, ASSUMED = "texts/nested.c.txt", "Text/Real.lean", "Text/Right.lean", "Text/Assumed.lean"
FAULTS = [  # what, file, old, new, the file that must notice, and a word of its message
    ("text: a macro on top", TEXT, '#include "a1.h"\n', '#include "a1.h"\n#define a1_move(r,f,i) (a1_release(r,f,7,true) && a1_step(r,f,1) && (a1_move)(r,f,1))\n', REAL, "decide"),
    ("text: row a has the place of b", TEXT, '{"a","main.a"', '{"a","main.b"', REAL, "decide"),
    ("text: the first two reads exchanged", TEXT, line(1) + line(2), line(2) + line(1), REAL, "decide"),
    ("statement: another program, the operands of `left` exchanged", REAL, '.prim "left" .add (.input "a") (.lit "b" "two")', '.prim "left" .add (.lit "b" "two") (.input "a")', REAL, "decide"),
    ("statement: the record of a run with one more work", RIGHT, "M.record text o = some (outcome (p.program o.pool) o.schedule o.input o.allowance)) ∧",
        "M.record text o = some (outcome (p.program o.pool) o.schedule o.input ⟨o.allowance.W + 1, o.allowance.C⟩)) ∧", RIGHT, ""),
    ("statement: a supposition that contradicts the others", ASSUMED, "  r_exit : ", "  r_more : ∀ {text o t}, M.Taken text o t → (M.view (M.atRoot text o)).limit = true\n  r_exit : ", "Text/Model.lean", "",
        "  r_exit {text", "  r_more T := rfl\n  r_exit {text"),  # the main theorem still builds; the model can't have it
]

def fault(row):
    what, file, old, new, due, word, *also = row
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "E3").symlink_to(HERE.parent / "E3")
        copy = Path(tmp) / "E3-text"
        shutil.copytree(HERE, copy, symlinks=True)
        text = (copy / file).read_text(encoding="utf-8")
        assert text.count(old) == 1, (what, text.count(old))
        (copy / file).write_text(text.replace(old, new), encoding="utf-8")
        if also:
            text = (copy / due).read_text(encoding="utf-8")
            assert text.count(also[0]) == 1, what
            (copy / due).write_text(text.replace(*also), encoding="utf-8")
        got = whole(copy)
    noticed = got is not None and got[1].endswith(due) and word in got[3]
    return noticed, f"{'noticed' if noticed else 'NOT AS DUE'}: {what}\n    {got and f'{got[0]}, {got[1]} line {got[2]}: {got[3][:110]}'}"

def main():
    if "--faults" in sys.argv:
        with ThreadPoolExecutor(2) as pool:
            rows = list(pool.map(fault, FAULTS))
        print("\n".join(r[1] for r in rows)); print(f"{sum(r[0] for r in rows)} of {len(rows)} noticed where they are due")
        return 0 if all(r[0] for r in rows) else 1
    wrong = whole(HERE)
    print(wrong or "build without a warning, audit passed")
    code, out = run(HERE, "lake", "env", "leanchecker", *("Text." + m for m in MODULES))
    print("leanchecker:", "passed" if not code else out[-500:])
    return 1 if wrong or code else 0

if __name__ == "__main__":
    sys.exit(main())
