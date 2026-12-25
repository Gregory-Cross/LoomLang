#!/usr/bin/env python3
"""Do the proofs of this folder hold, and do the theorems say what they said?

    python3 -B checks/check.py             the theorem and four short texts
    python3 -B checks/check.py --texts     also the fourteen other texts, the audit, and textcheck4
    python3 -B checks/check.py --fresh     the same from nothing, in a temporary folder; with --texts too

One step after another, on one processor, so that the memory stays small (README.md has time and memory). Needs Lean 4.34.0, and ../E4 and ../E3.
The steps: the texts are the compiler's (texts.py); no file has the words `sorry`, `axiom` or `native_decide`, and none is left out; the build, without a warning;
the audit (Audit.lean); the program textcheck4 (tool.py); Lean's kernel again, from nothing, and the fingerprints (fingerprints.py). Exit 1 if one of them fails."""
import re, shutil, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE / "checks"), str(HERE.parent / "E3/checks")]
import fingerprints, texts, tool
from build import memory, run               # that of E3: one thread, one processor, and the largest memory


def sources(place):
    """Every file but what lake builds. A proof file runs code while it is built and could change a check or a list."""
    return {f: f.read_bytes() for f in place.rglob("*") if f.is_file() and not {".lake", "__pycache__"} & set(f.relative_to(place).parts)}


def words(place):
    """The first complaint about the files as texts, or nothing. The kernel is asked later; this is only quicker."""
    files = [place / "Text.lean", place / "Texts.lean", *sorted((place / "Text").glob("**/*.lean"))]
    named = set(re.findall(r"(?m)^import (\S+)", "\n".join(f.read_text(encoding="utf-8") for f in files[:2])))
    for f in files:
        text = re.sub(r"/-.*?-/|--[^\n]*", "", f.read_text(encoding="utf-8"), flags=re.S)
        for word in ("sorry", "axiom", "native_decide"):
            if re.search(rf"\b{word}\b", text):
                return f"{f.relative_to(place)} has the word {word} outside a comment"
        if ".".join(f.relative_to(place).with_suffix("").parts) not in {*named, "Text", "Texts"}:
            return f"{f.relative_to(place)} is imported by neither Text.lean nor Texts.lean"


def step(name, args, place):
    began = time.time()
    code, out, top = run(args, place)
    bad = code or "warning:" in out
    print(out[-4000:] + f"{name}: failed" if bad else f"{name}: passed in {time.time() - began:.0f} s{memory(top)}", flush=True)
    return not bad, out


def check(place=HERE, more=False, look=True):
    """`look`: also the steps that only read files."""
    if look and (wrong := words(place)):
        print(wrong)
        return False
    given = sources(place)
    if not step("build", ["lake", "build", "Text"], place)[0]:
        return False
    if more:
        if not tool.check(place):       # first, since a text that isn't accepted costs Lean's `decide` more than 11 GB below, and seconds here
            return False
        if not step("build of the other texts", ["lake", "build", "Texts", "LoomE4.Decode"], place)[0]:
            return False
        good, out = step("audit", ["lake", "env", "lean", "checks/Audit.lean"], place)
        said = re.sub(r"(?m)^\S+: info: ", "", out).strip()
        print(said if good else "")
        if not good or not re.search(r"axioms: [1-9]\d* theorems, none on more than ", said):
            return False
    if sources(place) != given:
        print("sources: a proof file changed a file while it was built")
        return False
    return fingerprints.check(more, place=place)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    more = "--texts" in sys.argv[1:]
    if not texts.check():
        return 1
    if "--fresh" not in sys.argv[1:]:
        return 0 if check(more=more) else 1
    with tempfile.TemporaryDirectory() as tmp:
        for e in ("E3", "E4", HERE.name):
            shutil.copytree(HERE.parent / e, Path(tmp) / e, ignore=shutil.ignore_patterns(".lake", "__pycache__"))
        return 0 if check(Path(tmp) / HERE.name, more) else 1


if __name__ == "__main__":
    sys.exit(main())
