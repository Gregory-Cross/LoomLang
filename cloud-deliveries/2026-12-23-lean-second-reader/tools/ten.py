#!/usr/bin/env python3
"""ten.py BUILT_TREE [WORD]: ten faults of the second reader, each in a copy of the built folder; the named check must end with 1."""
import re, shutil, subprocess, sys, tempfile, os
from queue import Queue
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
TREE = Path(sys.argv[1]).resolve(); HERE = "reference/lean/E3/"
P = "LoomE3/Programs/"
DEF = "Nonempty A ∧ ∀ a, P.enters none (enc a) = true ∧ Returns"
SOLVES = [(P+"Parity.lean","⟨⟨0⟩, fun n","⟨.inl trivial, fun n"),(P+"TupleSum.lean","⟨⟨[]⟩, fun l","⟨.inl trivial, fun l"),(P+"Sum.lean","⟨⟨0⟩, fun n","⟨.inl trivial, fun n"),
          (P+"Gcd.lean","⟨⟨(0, 0)⟩, fun q","⟨.inl trivial, fun q"),(P+"Search.lean","⟨⟨(0, [])⟩, fun q","⟨.inl trivial, fun q")]
IFF = ("LoomE3/Rules.lean","?Nonempty A ∧ ∀ a, P.enters none (enc a) = true ∧ ∃","(True ∨ Nonempty A) ∧ ∀ a, P.enters none (enc a) = true ∧ ∃")
def line(n, f):
    def go(t): l = t.split("\n"); l[n] = f(l[n]); return "\n".join(l)
    return go
def swap(t): l = t.split("\n"); l[1], l[2] = l[2], l[1]; return "\n".join(l)
FAULTS = [
 ("1 a claim about no input passes; every proof is mended", "build", [("LoomE3/Rules.lean", DEF, "(True ∨ " + DEF.replace("Nonempty A ∧", "Nonempty A) ∧")), IFF, *SOLVES]),
 ("2 the document of parity takes away 3", "build", [("checks/programs.jsonl", line(0, lambda l: l.replace('"v4":2', '"v4":3')), None)]),
 ("3 two documents change places", "build", [("checks/programs.jsonl", swap, None)]),
 ("4 the failure of the search is claimed for x = n only", "build", [(P+"Search.lean", "theorem fails_whole (x n : Nat) :", "theorem fails_whole (x n : Nat) (_ : x = n) :")]),
 ("5 a file with `sorry` that nothing imports", "build", [("LoomE3/Loose.lean", lambda t: "theorem loose : 1 = 2 := by sorry\n", None)]),
 ("6 one finished run tells the rest only without a schedule; mended", "build", [("LoomE3/Refused.lean", "(hf : o.result.finished = true) :\n    Behaves P σ x o.result", "(hf : o.result.finished = true) (_ : σ = none := by rfl) :\n    Behaves P σ x o.result")]),
 ("7 the reader takes sub for add, and add for sub", "build", [("LoomE3/Decode.lean", '("add", PrimOp.add), ("sub", .sub)', '("add", PrimOp.sub), ("sub", .add)')]),
 ("8 the second kernel run is given no file", "build", [("checks/build.py", 'place.glob("LoomE3/**/*.lean")', 'place.glob("LoomE3/**/*.leen")')]),
 ("9 the table of prices trusts the compiler", "build", [(P+"Parity.lean", "decide +kernel", "native_decide")]),
 ("10 a program is let in if some schedule lets it in; mended", "build", [("LoomE3/Rules.lean", DEF, DEF.replace("P.enters none (enc a) = true", "(∃ σ, P.enters σ (enc a) = true)")),
      (P+"Parity.lean", "⟨enters n, whole n⟩", "⟨⟨none, enters n⟩, whole n⟩"), (P+"TupleSum.lean", "⟨enters l, correct l⟩", "⟨⟨none, enters l⟩, correct l⟩"),
      (P+"Sum.lean", "fun n => ⟨by simp only [Program.enters, Bool.and_eq_true]; exact ⟨⟨⟨admitted, rfl⟩, by decide⟩, rfl⟩,", "fun n => ⟨⟨none, by simp only [Program.enters, Bool.and_eq_true]; exact ⟨⟨⟨admitted, rfl⟩, by decide⟩, rfl⟩⟩,"),
      (P+"Gcd.lean", "fun q => ⟨by simp only [Program.enters, Bool.and_eq_true]; exact ⟨⟨⟨admitted, rfl⟩, by decide⟩, rfl⟩,", "fun q => ⟨⟨none, by simp only [Program.enters, Bool.and_eq_true]; exact ⟨⟨⟨admitted, rfl⟩, by decide⟩, rfl⟩⟩,"),
      (P+"Search.lean", "fun q => ⟨by\n", "fun q => ⟨⟨none, by\n"), (P+"Search.lean", "by decide⟩, rfl⟩,\n", "by decide⟩, rfl⟩⟩,\n")]),
]
CPUS = Queue()
for c in sorted(os.sched_getaffinity(0)): CPUS.put(c)      # build.py stays on the lowest processor it is allowed
def plant(f):
    cpu = CPUS.get()
    try: return on(f, cpu)
    finally: CPUS.put(cpu)
def on(f, cpu):
    title, check, edits = f
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp) / "t"; shutil.copytree(TREE, t, symlinks=True, ignore=shutil.ignore_patterns(".git", "dot-*", "cloud-*"))
        for file, old, new in edits:
            p = t / HERE / file; s = p.read_text(encoding="utf-8") if p.exists() else ""
            if callable(old): u = old(s); assert u != s, title
            else:
                may = old.startswith("?"); old = old.lstrip("?")
                if may and old not in s: continue
                assert s.count(old) == 1, (title, file, s.count(old), old); u = s.replace(old, new)
            p.write_text(u, encoding="utf-8")
        r = subprocess.run([sys.executable, "-B", f"checks/{check}.py"], cwd=t / HERE, capture_output=True, text=True, preexec_fn=lambda: os.sched_setaffinity(0, {cpu}), env={**os.environ, "LEAN_NUM_THREADS": "1"})
        out = (r.stdout + r.stderr).split("\n")
        said = next((l for l in out if re.search(r"error|warning:|failed", l)), out[-2] if len(out) > 1 else "")
        return f"{'noticed    ' if r.returncode == 1 else 'NOT NOTICED'} exit {r.returncode}  {title}\n      {said.strip()[:220]}"
word = sys.argv[2] if len(sys.argv) > 2 else ""
with ThreadPoolExecutor(CPUS.qsize()) as pool:
    for r in pool.map(plant, [("0 control: no fault", "build", [])] + FAULTS if not word else [f for f in FAULTS if f[0].startswith(word)]): print(r, flush=True)
