"""python3 lean_faults.py BUILT_TREE NUMBER...   My faults on 01 to 05 and on the step to edition 4. BUILT_TREE holds reference/lean (built) and examples.
Each is planted in a copy; the folder's own checks/check.py must refuse it, and again after the fingerprints were written anew without reading."""
import re, shutil, subprocess, sys, tempfile
from pathlib import Path
E3, E4 = "reference/lean/E3-shelf", "reference/lean/E4-shelf"
FAULTS = [
 ("the step to edition 4 holds only for runs that nobody interrupts", E4, [("Shelf4/Carry.lean", "theorem same_runs {P : Program} {σ : Schedule} {x : Value} {k : Pair} {o : Outcome} (h : Runs P σ x k o) :", "theorem same_runs {P : Program} {σ : Schedule} {x : Value} {k : Pair} {o : Outcome} (h : Runs P σ x k o) (_ : σ = Option.none := by rfl) :")]),
 ("the step to edition 4 forgets the choices that a program declares", E4, [("Shelf4/Carry.lean", "⟨P.declared.map choice, P.defs.map", "⟨[], P.defs.map")]),
 ("back to edition 3 only under no schedule", E4, [("Shelf4/Carry.lean", "theorem returned_back {P", "theorem returned_back0 {P"), ("Shelf4/Carry.lean", "end LoomE3\n", "theorem returned_back {P : Program} {σ : LoomE4.Schedule} {y w : LoomE4.Value} {k : LoomE4.Pair} {o : LoomE4.Outcome}\n    (h : LoomE4.Runs P.on4 σ y k o) (hr : o.result = .returned w) (_ : 0 < k.C ∨ σ = σ := by exact .inr rfl) (_ : k.W ≠ 0 := by assumption) :\n    ∃ k₀ o₀, Runs P none (lower y) k₀ o₀ ∧ o₀.result = .returned (lower w) := returned_back0 h hr\nend LoomE3\n"), ("Shelf4/First.lean", "LoomE3.returned_back h hy", "LoomE3.returned_back0 h hy")]),
 ("01 may be let in or not, all proofs mended", E3, [("Shelf/First.lean", "theorem enters (x : Value) : program.enters none x = x.ok program := by\n  simp [Program.enters, show program.admitted = true by decide, show program.screened = true by decide, Program.scheduleOk]\n\nend First01", "theorem enters (x : Value) (h : program.enters none x = true) : x.ok program = true := by\n  simp [Program.enters] at h; exact h.1.1.2\n\nend First01")]),
 ("a paid run no longer says what is left, all proofs mended", E3, [("Shelf/ProofTools.lean", "total o.trace = p ∧ k = p + o.bal) ∨", "total o.trace = p) ∨"), ("Shelf/ProofTools.lean", "exact .inl ⟨hk, h₁ hk⟩", "exact .inl ⟨hk, (h₁ hk).1, (h₁ hk).2.1⟩")]),
 ("the theorems on 01 are about x + 3, all proofs mended, the shelf's file as it was", E3, [("Shelf/First.lean", '(.lit (at_ "right") (.nat 2))', '(.lit (at_ "right") (.nat 3))'), ("Shelf/First.lean", ".nat (n + 2)\n", ".nat (n + 3)\n"), ("Shelf/First.lean", "(addQuote n 2).work, bits (n + 2)", "(addQuote n 3).work, bits (n + 3)"),
   ("Shelf/First.lean", "(First01.answer (.nat 3), First01.price (.nat 3)) = (.nat 5, ⟨32, 3⟩) ∧ ", "(First01.answer (.nat 3)) = .nat 6 ∧ ")]),
]
bad = 0
for n in map(int, sys.argv[2:]):
    title, folder, changes = FAULTS[n - 1]
    with tempfile.TemporaryDirectory() as t:
        t = Path(t) / "t"; shutil.copytree(sys.argv[1], t, symlinks=True)
        for f, a, b in changes:
            p = t / folder / f; s = p.read_text(encoding="utf-8"); assert s.count(a) == 1, (title, s.count(a), a); p.write_text(s.replace(a, b), encoding="utf-8")
        run = lambda *w: subprocess.run([sys.executable, "-B", "checks/check.py", *w], cwd=t / folder, capture_output=True, text=True, encoding="utf-8")
        a = run(); built = "build: passed" in a.stdout
        first = [l for l in a.stdout.splitlines() if re.search(r"moved or new|isn't|another|failed|error", l)][:3]
        w = subprocess.run([sys.executable, "-B", "../E3/checks/fingerprints.py", "--write"], cwd=t / folder, capture_output=True, text=True); b = run() if built else a
        print(f"{'noticed' if a.returncode and built else 'NOT BUILT' if not built else 'MISSED'}; fingerprints written anew: {'noticed' if b.returncode else 'missed'} | {n} {title}\n    {' / '.join(x.strip()[:170] for x in first) or a.stdout[-900:]}\n    then: {b.stdout.strip().splitlines()[-1][:200] if b.stdout.strip() else b.stderr[-200:]}", flush=True)
        bad += not (a.returncode and built)
sys.exit(bad > 0)
