#!/usr/bin/env python3
"""Build the theorems of this folder on the Lean text as it stands at commit e907dbfa, audit them, and plant faults.

    check.py [--text BUILT]     lean and lake 4.34.0 on PATH

The text is taken with `git archive` into a temporary folder and built there; --text names a copy already built.
Then the files of Proved/ are compiled, Audit.lean is run, and each fault below is planted in a copy of its own and
must be refused. For each the first declaration that breaks is printed. Exit 1 if anything is not as it should be."""
import argparse, io, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMIT = "e907dbfa"
ORDER = ["General", "Parity", "ParityWrong", "TupleSum", "TupleSumWrong", "Examples"]
P, T, G = "Proved/Parity.lean", "Proved/TupleSum.lean", "Proved/General.lean"
FAULTS = [  # name, file, old, new
    ("parity: 1 for one becomes 0", P, '(1,.lit (at_ "oneBase") (.nat 1))]\n    (some branch)\ndef', '(1,.lit (at_ "oneBase") (.nat 0))]\n    (some branch)\ndef'),
    ("parity: one is taken away, not two", P, '(.lit (at_ "two") (.nat 2))', '(.lit (at_ "two") (.nat 1))'),
    ("parity: the number instead of the call", P, "(some branch)\ndef program", '(some (.loc (at_ "rec") 0))\ndef program'),
    ("parity statement: the other remainder", P, "o.result = .returned (.nat (n % 2)) ∧", "o.result = .returned (.nat ((n + 1) % 2)) ∧"),
    ("parity statement: price without the entry", P, "Pair := entryQuote.price + price n", "Pair := price n"),
    ("parity statement: cut at the full work", P, "⟨(fullPrice n).W-1,(fullPrice n).C⟩", "⟨(fullPrice n).W,(fullPrice n).C⟩"),
    ("parity formula: work of a visit less one", P, "5 * a + 14 +", "5 * a + 13 +"),
    ("parity formula: construction less one", P, "3 * (n / 2) + 3 := by", "3 * (n / 2) + 2 := by"),
    ("sum: begins with the second field", T, '.lit ⟨"sum", "i0"⟩ (.nat 0)', '.lit ⟨"sum", "i0"⟩ (.nat 1)'),
    ("sum: one field too far", T, "[(0, next)] (some", "[(0, next), (1, next)] (some"),
    ("sum: the position stays", T, '(.lit (at_ "one") (.nat 1)),', '(.lit (at_ "one") (.nat 0)),'),
    ("sum statement: one more", T, "(.nat l.sum) (fullPrice (l.map .nat)) := by", "(.nat (l.sum + 1)) (fullPrice (l.map .nat)) := by"),
    ("general: the axes exchanged", G, "(r.axis = .work ∧ k.W < p.W) ∨ (r.axis = .construction ∧ k.C < p.C) := by", "(r.axis = .construction ∧ k.W < p.W) ∨ (r.axis = .work ∧ k.C < p.C) := by"),
    ("general: cut exactly if covered", G, "o.result.isCut = true ↔ ¬ p ≤ k", "o.result.isCut = true ↔ p ≤ k"),
    ("general: sum of digits less one", G, "(m + 1) * bits m + 1 := by", "(m + 1) * bits m := by"),
    ("audit: a proof left out", P, "theorem mod_step (n : Nat) : (n+2) % 2 = n % 2 := by omega", "theorem mod_step (n : Nat) : (n+2) % 2 = n % 2 := by sorry"),
    ("audit: an axiom", P, "theorem mod_step (n : Nat) : (n+2) % 2 = n % 2 := by omega", "axiom mod_step (n : Nat) : (n+2) % 2 = n % 2"),
    ("audit: another document", "documents.jsonl", '"oneBase":["literal","v1"]', '"oneBase":["literal","v0"]'),
]


def lean(place, text, args):
    env = {**os.environ, "LEAN_PATH": f"{text / '.lake/build/lib/lean'}:{place}", "LEAN_NUM_THREADS": "1"}
    p = subprocess.run(["lean", *args], cwd=place, env=env, capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout + p.stderr


def build(place, text):
    """None and the audit's words if all is well, else what broke."""
    for m in ORDER:
        code, out = lean(place, text, ["-o", f"Proved/{m}.olean", f"Proved/{m}.lean"])
        if code or "error" in out or ("warning" in out and "sorry" not in out):
            at = re.search(r"\.lean:(\d+):", out)
            lines = (place / f"Proved/{m}.lean").read_text().split("\n")[: int(at[1])] if at else []
            names = [x for l in lines for x in re.findall(r"^(?:theorem|def|example)\s*(\S*)", l)]
            return f"{m}.{names[-1] if names else '?'}", out
    code, out = lean(place, text, ["Audit.lean"])
    return (("Audit", out) if code or out.count("the program of the theorems") != 2 else (None, out))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--text", type=Path); a = ap.parse_args(); began = time.time()
    for f in sorted((HERE / "Proved").glob("*.lean")):
        bare = re.sub(r"/-.*?-/|--[^\n]*", "", f.read_text(), flags=re.S)
        if re.search(r"\b(sorry|axiom|native_decide)\b", bare): print("forbidden word in", f.name); return 1
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp); text = a.text and a.text.resolve()
        if not text:
            root = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=HERE, capture_output=True, text=True, check=True)
            tar = subprocess.run(["git", "archive", COMMIT, "reference/lean/E3"], cwd=root.stdout.strip(), capture_output=True, check=True)
            tarfile.open(fileobj=io.BytesIO(tar.stdout)).extractall(tmp / "t", filter="data")
            text = tmp / "t/reference/lean/E3"
            subprocess.run(["lake", "build", "LoomE3"], cwd=text, check=True, capture_output=True)
        def copy(name):
            shutil.copytree(HERE, tmp / name, ignore=shutil.ignore_patterns("*.olean", "__pycache__")); return tmp / name
        print(subprocess.run(["lean", "--version"], capture_output=True, text=True).stdout.strip())
        broke, out = build(copy("right"), text)
        print(re.sub(r"^\S+: info: ", "", out.strip(), flags=re.M))
        if broke: print("FAILED at", broke); return 1
        print(f"right version: passed, {time.time() - began:.0f} s\n")
        def one(i):
            name, file, old, new = FAULTS[i]; place = copy(f"f{i}"); f = place / file; s = f.read_text()
            assert s.count(old) >= 1, name
            f.write_text(s.replace(old, new)); return build(place, text)
        with ThreadPoolExecutor(min(3, os.cpu_count() or 1)) as ex: got = list(ex.map(one, range(len(FAULTS))))
        for (name, *_), (broke, out) in zip(FAULTS, got): print(f"fault, {name}: " + (f"noticed at {broke}" if broke else "NOT NOTICED"))
        print(f"{sum(b is not None for b, _ in got)} of {len(FAULTS)} faults noticed, {time.time() - began:.0f} s")
        return any(b is None for b, _ in got)


if __name__ == "__main__": sys.exit(main())
