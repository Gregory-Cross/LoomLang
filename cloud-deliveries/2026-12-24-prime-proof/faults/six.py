"""Six planted faults in the worker's text. usage: python3 -B six.py TREE SCRATCH NUMBER...
TREE: a clone in which the 66 patches are applied and built. For each fault, in a copy: 1. Counter.lean, compiled by Lean, shows a run
that makes the final theorem false; 2. the build of the final theorem must fail. Without the fault, Counter.lean must fail."""
import os, pathlib, re, shutil, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "runs"))
from cert import cert
T = "reference/lean/"
P, M, B, R = (T + "E3-shelf/Shelf/Prime/PrimeProgram.lean", T + "E3-shelf/Shelf/Prime/PrimeMath.lean",
              T + "E3-shelf/Shelf/Prime/PrimeBridge.lean", T + "E3/LoomE3/Price.lean")
no = lambda s: f'(.lit ⟨{s}⟩ (.case ⟨"truth",2⟩ 0 (.tuple [])))'
ok = lambda s: f'(.lit ⟨{s}⟩ (.case ⟨"truth",2⟩ 1 (.tuple [])))'
two = '.case ⟨"pcert", 2⟩ 0 .empty'
def node(g, *rows):
    return f'.case ⟨"pcert", 2⟩ 1 (.tuple [.nat {g}, .tuple [' + ", ".join(f".tuple [.nat {q}, .nat {k}, .nat {t}, {c}]" for q, k, t, c in rows) + "]])"
FAULTS = [   # title, file, old, new, number, certificate, steps
    ("program: a row may have q·t > n − 1", P, no('"rows","s124"'), ok('"rows","s124"'), 15, node(4, (2, 1, 7, two), (7, 1, 3, cert(7)))),
    ("program: g^(n−1) may be more than 1 modulo n", P, no('"prime","s136"'), ok('"prime","s136"'), 9, node(2, (2, 3, 4, two))),
    ("program: a product that is too large counts as n − 1", P, '(.lit ⟨"prod","s27"⟩ (.nat 0))', '(.loc ⟨"prod","s27"⟩ 3)', 15, node(4, (2, 4, 7, two))),
    ("statement: prime means at least 3", M, "  2 ≤ n ∧ ∀ d : Nat", "  3 ≤ n ∧ ∀ d : Nat", 2, two),
    ("statement: the answer no counts as the yes", B, 'def yes : Value := .case ⟨"prime",1⟩ 0 .empty', "def yes : Value := .case truth 0 .empty", 4, two),
    ("definition of a run: numbers with equally many digits compare as equal", R, "else if x = y then 1 else 2) .empty",
     "else if bits x = bits y then 1 else 2) .empty", None, two),    # the input has a third field
]
COUNTER = """import Shelf.Prime.PrimeProgram
open LoomE3 LoomE3.ShelfPrime
-- the three definitions of the statement, copied by six.py from the worker's files as they are now
DEFS
def c : Value := %s
def isYes : Option Outcome → Bool
  | some ⟨.returned (.case d i (.tuple [])), _, _⟩ => decide (.case d i (.tuple []) = yes')
  | _ => false
theorem false_now : ¬ ∀ v σ k o, Runs program σ v k o → o.result = .returned yes → ∃ n c, v = question n c ∧ PrimeNat n := by
  intro h
  have hr : (runFor program none 60000 (start (%s) ⟨1000000, 1000000⟩)).any (fun o => tag o.result) = true := by decide +kernel
  cases ho : runFor program none 60000 (start (%s) ⟨1000000, 1000000⟩) with
  | none => rw [ho] at hr; cases hr
  | some o =>
    rw [ho] at hr
    obtain ⟨n, c', hv, hp⟩ := h _ _ _ _ (runFor_ends ho) (tag_yes hr)
    %s
#print axioms false_now
"""
HEAD = """def tag : End → Bool
  | .returned (.case ⟨a, i⟩ j (.tuple [])) => match yes with
    | .case ⟨b, i'⟩ j' (.tuple []) => decide (a = b) && decide (i = i') && decide (j = j')
    | _ => false
  | _ => false
theorem tag_yes {e : End} (h : tag e = true) : e = .returned yes := by
  unfold tag at h
  split at h
  · simp only [yes, Value.empty, truth, Bool.and_eq_true, decide_eq_true_eq] at h
    obtain ⟨⟨rfl, rfl⟩, rfl⟩ := h; rfl
  · cases h
"""
COUNTER = re.sub(r"def isYes.*?\| _ => false\n", lambda m: HEAD, COUNTER, flags=re.S)

def run(args, cwd):
    p = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env={**os.environ, "LEAN_NUM_THREADS": "1"})
    return p.returncode, p.stdout

def defs(there):
    """PrimeNat, yes and question from the files, with or without the fault. A fault in PrimeNat also breaks the lemmas beside it."""
    a = re.search(r"def PrimeNat.*?\n\n", (there / M).read_text(), re.S)[0]
    b = re.search(r"def yes .*?\n\n", (there / B).read_text(), re.S)[0]
    return a + b

def main():
    tree, scratch = map(pathlib.Path, sys.argv[1:3])
    for i in map(int, sys.argv[3:]):
        title, file, old, new, n, c = FAULTS[i - 1]
        there = scratch / f"six{i}"
        shutil.copytree(tree / "reference/lean", there / "reference/lean")
        shelf = there / "reference/lean/E3-shelf"
        d = {15: 3, 9: 3, 4: 2}.get(n)
        end = ("simp [question] at hv" if n is None else "injection hv with hv; injection hv with hn _; injection hn with hn; subst hn; " +
               ("have := hp.1; omega" if n == 2 else f"have := hp.2 {d} ⟨{n // d}, rfl⟩; omega"))
        number = ('.tuple [.nat 2, .case ⟨"claim", 3⟩ 0 c, .nat 0]' if n is None else f'.tuple [.nat {n}, .case ⟨"claim", 3⟩ 0 c]')
        write = lambda: (shelf / "Counter.lean").write_text((COUNTER % (c, number, number, end)).replace("DEFS\n", defs(there)))
        write()
        code0, out0 = run(["lake", "env", "lean", "Counter.lean"], shelf)
        f = there / file
        text = f.read_text()
        assert text.count(old) == 1, (title, text.count(old))
        f.write_text(text.replace(old, new))
        write()
        code, out = run(["lake", "build", "Shelf.Prime.PrimeProgram"], shelf)
        code1, out1 = (run(["lake", "env", "lean", "Counter.lean"], shelf) if not code else (9, out[-900:]))
        code2, out2 = run(["lake", "build", "Shelf.Prime.Finish"], shelf)
        bad = [l for l in out2.splitlines() if l.startswith("error: Shelf") or l.startswith("error: LoomE3")]
        print(f"fault {i}. {title}\n  counterexample {"of three fields" if n is None else n}: before the fault it {'fails' if code0 else 'PASSES (WRONG)'}; with it {'the theorem is false' if not code1 else 'NOT SHOWN: ' + out1[-900:]}"
              f"{' ' + out1.strip().splitlines()[-1] if not code1 else ''}\n  the proof: {'does not build any more' if code2 else 'STILL BUILDS (WRONG)'}: {(bad or ['?'])[0][:170]}", flush=True)
        shutil.rmtree(there)
main()
