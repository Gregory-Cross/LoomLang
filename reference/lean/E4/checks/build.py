#!/usr/bin/env python3
"""Check 3: this folder builds without a warning on top of ../../E3, and rests on no more than Lean's three axioms.

    build.py [--fresh]

Check 3 of ../../E3, whose helpers it uses, for this library: no `sorry`, no `native_decide`, the audit, the search for axioms from outside, and Lean's kernel once more on
every file. --fresh builds both folders from nothing in a temporary place. Exit 1 if anything fails."""
import re, shutil, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "E3/checks"))
from build import beside, memory, run                             # that of E3: this file runs as __main__


def check(place):
    files = sorted(place.glob("LoomE4/**/*.lean"))
    for file in [*place.glob("*.lean"), *files]:
        text = re.sub(r"/-.*?-/|--[^\n]*", "", file.read_text(encoding="utf-8"), flags=re.S)
        for word in ("sorry", "admit", "native_decide", "axiom"):
            if re.search(rf"\b{word}\b", text):
                print(f"{file.relative_to(place)} has the word {word} outside a comment")
                return 1
    began = time.time()
    code, out, top = run(["lake", "build"], place)
    if code or "warning:" in out:
        print(out[-6000:])
        print("build: " + ("failed" if code else "warnings"))
        return 1
    print(f"build: passed in {time.time() - began:.0f} s{memory(top)}")
    code, out, top = run(["lake", "env", "lean", "checks/Audit.lean"], place)
    print(re.sub(r"^\S+: info: ", "", out.strip(), flags=re.M))
    print(f"audit: {'failed' if code else 'passed'}{memory(top)}")
    counts = re.findall(r"axioms: (\d+) theorems, with those that Lean generates; none rests on more than ", out)
    if code or len(counts) != 1 or int(counts[0]) == 0 or not beside(place, "LoomE4,Borrow"):
        return 1
    modules = ["Borrow", "LoomE4", *(".".join(f.relative_to(place).with_suffix("").parts) for f in files)]
    code, out, top = run(["lake", "env", "leanchecker", *modules], place)
    print(out.strip()[-2000:] + f"kernel again: {len(modules)} files {'failed' if code else 'passed'}{memory(top)}")
    return 1 if code or not modules else 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--fresh" not in sys.argv[1:]:
        return check(HERE)
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("E3", "E4"):
            shutil.copytree(HERE.parent / name, Path(tmp) / name, ignore=shutil.ignore_patterns(".lake", "__pycache__"))
        return check(Path(tmp) / "E4")


if __name__ == "__main__":
    sys.exit(main())
