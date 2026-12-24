"""eight.py E3-SHELF [n...] : eight faults of the second reader in the statements and definitions of the shorter proof, each run through the
folder's own check in a copy. They are made so that the folder still builds if nothing pins what they change."""
import sys, pathlib, tempfile, re, concurrent.futures as cf
P = pathlib.Path; HERE = P(sys.argv[1]).resolve(); sys.path.insert(0, str(HERE/"checks")); sys.dont_write_bytecode = True
import check as c
D, V, T, M = "Shelf/Double.lean", "Shelf/Prime/Proved.lean", "Shelf/Prime/Tree.lean", "Shelf/Meaning.lean"
def tautology(files):                      # Good becomes "the program accepts it", so yes_iff_good says nothing any more
    t = re.sub(r"\bGood\b", "Fine", files[T]); files[T] = t.replace("end LoomE3.ShelfPrime", "/-- c is a right certificate for n. -/\ndef Good (n : Nat) (c : Value) : Prop := Is Yes (program.value 9 [.nat n, c])\nend LoomE3.ShelfPrime")
    v = files[V]
    for a, b in ((r"fun ⟨n, c, h, h'⟩ => ⟨n, c, h, good_of_yes n c h'⟩, fun ⟨n, c, h, h'⟩ => ⟨n, c, h, yes_of_good h'⟩", r"fun h => h, fun h => h"),
                 ("⟨n, c, rfl, yes_of_good h⟩", "⟨n, c, rfl, h⟩"), ("rfl ?_ ?_ ?_ h\n", "rfl ?_ ?_ ?_ (good_of_yes n c h)\n"), ("good_prime good1009", "good_prime (good_of_yes _ _ good1009)")):
        assert v.count(a) == 1, a; v = v.replace(a, b)
    v = v.replace("Good.rec", "Fine.rec")
    for n in ("good3", "good7", "good1009"):
        v = re.sub(rf"(theorem {n} : Good \d+ \w+ :=)\n  (.*?)(?=\ntheorem|\n\n)", lambda m: m[1] + "\n  yes_of_good (" + m[2].replace(" good3 ", " (good_of_yes _ _ good3) ").replace(" good7 ", " (good_of_yes _ _ good7) ") + ")", v, flags=re.S)
    files[V] = v
def sub(f, a, b):
    def go(files): assert files[f].count(a) == 1, (a, files[f].count(a)); files[f] = files[f].replace(a, b)
    return go
def both(*fs): return lambda files: [f(files) for f in fs]
F = [("06: answerRun speaks of the yes alone, a no may be wrong", sub(D, "theorem answerRun {σ x k o v} (h : Runs program σ x k o) (hv : o.result = .returned v) : v = answer x := by",
        "theorem answerRun {σ x k o v} (h : Runs program σ x k o) (hv : o.result = .returned v) (_ : v = yes) : v = answer x := by") ),
     ("06: the price holds for a pair without further fields only", both(sub(D, "theorem whole (n q : Nat) (more : List Value) : Returns program (input n q more) (if n = q + q then yes else no) (price n q) := by",
        "theorem whole (n q : Nat) (more : List Value) (hm : more = []) : Returns program (input n q more) (if n = q + q then yes else no) (price n q) := by"), sub(D, "Computes program [input n q more] body", "Computes program [input n q []] body"), sub(D, "  refine cast (congrArg _ (Pair.ext' ?_ ?_)) h\n", "  rw [hm]\n  refine cast (congrArg _ (Pair.ext' ?_ ?_)) h\n"))),
     ("08: accepts promises one lucky run, not every allowance from a price on", sub(V, "theorem accepts {n : Nat} {c : Value} (h : Good n c) : ∃ p, Returns program (question n c) yes p :=\n  returns_of_value ((check_iff _).2 ⟨n, c, rfl, yes_of_good h⟩)",
        "theorem accepts {n : Nat} {c : Value} (h : Good n c) : ∃ σ k o, Runs program σ (question n c) k o ∧ o.result = .returned yes :=\n  value_iff_run.1 ((check_iff _).2 ⟨n, c, rfl, yes_of_good h⟩)")),
     ("08: right certificate means: accepted by the program", tautology),
     ("08: enters_good holds only for certificates that are let in", sub(V, "theorem enters_good {n c} (h : Good n c) : program.enters none (question n c) = true := by", "theorem enters_good {n c} (h : Good n c) (_ : c.ok program = true) : program.enters none (question n c) = true := by")),
     ("08: 0 counts as a divisor that a prime may have", both(sub("Shelf/Prime/Lucas.lean", "d ∣ n → d = 1 ∨ d = n\n", "d ∣ n → d = 1 ∨ d = n ∨ d = 0\n"),)),
     ("tool: a value is known only from runs without interruption", sub(M, "theorem value_of_run {P σ x k o v} (h : Runs P σ x k o)", "theorem value_of_run {P x k o v} (h : Runs P none x k o)")),
     ("tool: value_iff_run loses its way back", sub(M, "P.value P.entry [x] = some v ↔ ∃ σ k o, Runs P σ x k o ∧ o.result = .returned v := by\n  constructor\n  · intro h", "P.value P.entry [x] = some v → ∃ σ k o, Runs P σ x k o ∧ o.result = .returned v := by\n  refine (Iff.mp ?_ : _)\n  constructor\n  · intro h"))]
F[0] = (F[0][0], both(F[0][1], sub(D, "(yes_iff x).1 (answerRun h hy).symm", "(yes_iff x).1 (answerRun h hy rfl).symm")))
F[1] = (F[1][0], both(F[1][1], sub(D, ":= whole 6 3 []", ":= whole 6 3 [] rfl"), sub(D, ":= whole 6 2 []", ":= whole 6 2 [] rfl")))
F[2] = (F[2][0], both(F[2][1], sub(V, "  obtain ⟨_, h⟩ := accepts h\n  have := (Returns.unique h refuses7).1; simp [yes, truth] at this", "  obtain ⟨σ, k, o, h, hy⟩ := accepts h\n  obtain ⟨o', h', _, hs, _⟩ := refuses7 ⟨1124, 86⟩\n  have a := value_of_run h hy\n  rw [value_of_run h' (hs ⟨Nat.le_refl _, Nat.le_refl _⟩).1] at a; simp [yes, truth] at a"),
        sub(V, "example : ∃ p, Returns program (question 1009 cert1009) yes p := accepts good1009", "example : ∃ σ k o, Runs program σ (question 1009 cert1009) k o ∧ o.result = .returned yes := accepts good1009")))
def one(i):
    name, f = F[i]
    with tempfile.TemporaryDirectory() as t:
        place = c.copy(P(t), True); files = {k: (place/k).read_text(encoding="utf-8") for k in (D, V, T, M, "Shelf/Prime/Lucas.lean")}; f(files)
        for k, b in files.items():
            if b != (place/k).read_text(encoding="utf-8"): (place/k).write_text(b, encoding="utf-8")
        said = []; code = c.check(place, lambda x: said.extend(str(x).splitlines()))
        return f"{'noticed' if code else 'NOT NOTICED'}: {name}: " + (next((l for l in said if "error" in l), said[-1])[:230])
with cf.ThreadPoolExecutor(3) as e:
    for r in e.map(one, [int(x) - 1 for x in sys.argv[2:]] or range(len(F))): print(r, flush=True)
