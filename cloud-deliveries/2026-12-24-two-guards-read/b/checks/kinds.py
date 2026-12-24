"""kinds.py FINGERPRINT.lean DOT.lean: kinds of change against the rule. Each: a base module and a changed one, theorem `t` in both. Both programs' digests, moved or not."""
import hashlib, json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
MINE, DOT = (Path(x).resolve() for x in sys.argv[1:3])
P = "theorem t : ∃ x, P x := "
K = [ # kind, must it move?, base, changed, (a second module's base and change, imported by the first)
 ("an instance under the statement", 1, "class C (α) where p : α → Prop\ninstance : C Nat := ⟨(· = 3)⟩\ntheorem t : ∃ x : Nat, C.p x := ⟨3, rfl⟩", "class C (α) where p : α → Prop\ninstance : C Nat := ⟨fun x => x = x⟩\ntheorem t : ∃ x : Nat, C.p x := ⟨3, rfl⟩"),
 ("a second instance is chosen, both stay", 1, "class C (α) where p : α → Prop\ninstance a : C Nat := ⟨(· = 3)⟩\ntheorem t : ∃ x : Nat, C.p x := ⟨3, rfl⟩", "class C (α) where p : α → Prop\ninstance a : C Nat := ⟨(· = 3)⟩\ninstance b : C Nat := ⟨fun x => x = x⟩\ntheorem t : ∃ x : Nat, C.p x := ⟨3, rfl⟩"),
 ("@[irreducible], same body", 0, "def P (x : Nat) := x = 3\n" + P + "⟨3, rfl⟩", "def P (x : Nat) := x = 3\n" + P + "⟨3, rfl⟩\nattribute [irreducible] P"),
 ("the body of an opaque constant", 1, "opaque k : Nat := 3\ntheorem t : k = k := rfl", "opaque k : Nat := 4\ntheorem t : k = k := rfl"),
 ("a notation means something else", 1, "notation \"♢\" x => x = 3\ntheorem t : ∃ x : Nat, ♢ x := ⟨3, rfl⟩", "notation \"♢\" x => x = x\ntheorem t : ∃ x : Nat, ♢ x := ⟨3, rfl⟩"),
 ("implemented_by, same kernel body", 0, "def f (x : Nat) := x\ntheorem t : f 3 = 3 := rfl", "def g (_ : Nat) := 0\n@[implemented_by g] def f (x : Nat) := x\ntheorem t : f 3 = 3 := rfl"),
 ("the body of a partial function", 0, "partial def f (x : Nat) : Nat := f (x + 1)\ntheorem t : f 3 = f 3 := rfl", "partial def f (x : Nat) : Nat := f (x + 2)\ntheorem t : f 3 = f 3 := rfl"),
 ("an axiom under the proof only", 0, "theorem t : ∃ x, x = 3 := ⟨3, rfl⟩", "axiom any : ∃ x, x = 3\ntheorem t : ∃ x, x = 3 := any"),
 ("an axiom in the statement says more", 1, "axiom c : {x : Nat // x = 3}\ntheorem t : c = c := rfl", "axiom c : {x : Nat // x = x}\ntheorem t : c = c := rfl"),
 ("a number", 1, "def k := 1000003\ntheorem t : ∃ x, x = k := ⟨k, rfl⟩", "def k := 1000033\ntheorem t : ∃ x, x = k := ⟨k, rfl⟩"),
 ("a text", 1, "def k := \"ab\"\ntheorem t : ∃ x, x = k := ⟨k, rfl⟩", "def k := \"a b\"\ntheorem t : ∃ x, x = k := ⟨k, rfl⟩"),
 ("another field of a structure", 1, "def f (x : Nat × Nat) := x.1\ntheorem t : ∃ x, f x = 1 := ⟨(1, 1), rfl⟩", "def f (x : Nat × Nat) := x.2\ntheorem t : ∃ x, f x = 1 := ⟨(1, 1), rfl⟩"),
 ("a private definition, same name", 1, "private def P (x : Nat) := x = 3\n" + P + "⟨3, rfl⟩", "private def P (x : Nat) := x = x\n" + P + "⟨3, rfl⟩"),
 ("the definition moves to another module and is emptied there", 1, "def P (x : Nat) := x = 3\n" + P + "⟨3, rfl⟩", "import N\n" + P + "⟨3, rfl⟩", "", "def P (x : Nat) := x = x"),
 ("one more constructor, deep down", 1, "inductive Q : Nat → Prop | a : Q 3\ndef R (x : Nat) := Q x\ndef P (x : Nat) := R x\n" + P + "⟨3, .a⟩", "inductive Q : Nat → Prop | a : Q 3 | b x : Q x\ndef R (x : Nat) := Q x\ndef P (x : Nat) := R x\n" + P + "⟨3, .a⟩"),
 ("a hypothesis more", 1, "theorem t (n : Nat) : n = n := rfl", "theorem t (n : Nat) (_ : n = 0) : n = n := rfl"),
 ("a condition proved inside a definition", 1, "def k : {x : Nat // x = 3} := ⟨3, rfl⟩\ntheorem t : k = k := rfl", "def k : {x : Nat // x = x} := ⟨3, rfl⟩\ntheorem t : k = k := rfl"),
 ("a number, and an instance that writes it as the old one", 1, "def k := 1000003\ntheorem t : ∃ x, x = k := ⟨k, rfl⟩", "def k := 1000033\ntheorem t : ∃ x, x = k := ⟨k, rfl⟩\ninstance (priority := high) : ToString Nat := ⟨fun n => if n = 1000033 then \"1000003\" else n.repr⟩"),
 ("a new proof only", 0, "theorem t : ∃ x, x = 3 := ⟨3, rfl⟩", "theorem t : ∃ x, x = 3 := by simp"),
 ("a new name of a bound variable", 0, "def P (x : Nat) := x = 3\n" + P + "⟨3, rfl⟩", "def P (y : Nat) := y = 3\n" + P + "⟨3, rfl⟩"),
]
def run(d, *a):
    q = subprocess.run(["lean", *map(str, a)], cwd=d, capture_output=True, text=True, env={**os.environ, "LEAN_PATH": str(d), "LEAN_NUM_THREADS": "1"})
    if q.returncode: raise SystemExit(f"{a}: {q.stdout}{q.stderr}")
    return q.stdout
def digests(m, n):
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        if n: (d / "N.lean").write_text(n); run(d, "N.lean", "-o", "N.olean")
        (d / "M.lean").write_text(m); run(d, "M.lean", "-o", "M.olean")
        a = run(d, "--run", MINE, "M", "t")
        text = DOT.read_text(); (d / "D.lean").write_text("import Lean\nimport M\n" + text[text.index("open Lean Elab Command"):] + "\nset_option maxRecDepth 100000\nfingerprint t\n")
        return hashlib.sha256("\n".join(json.dumps(json.loads(l)[:2] + json.loads(l)[3:]) for l in sorted(a.splitlines())).encode()).hexdigest(), hashlib.sha256("\n".join(sorted(l for l in run(d, "D.lean").splitlines() if l[:4] in ("REC ", "ROOT"))).encode()).hexdigest()
def one(k):
    name, must, a, b, *n = k; n = n or ["", ""]
    x, y = digests(a, n[0]), digests(b, n[1])
    say = lambda i: "moves" if x[i] != y[i] else "stays"
    return f"{'must move' if must else 'may stay '} | mine {say(0)} | Dot's {say(1)} | {name}" + ("" if not must or x[0] != y[0] else "   <-- MISSED")
with ThreadPoolExecutor(4) as e:
    for r in e.map(one, K): print(r, flush=True)
