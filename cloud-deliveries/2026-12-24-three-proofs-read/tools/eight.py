"""eight.py E3-SHELF [AUDIT or - [N ...]] : eight weakenings of definitions and statements of programs 11, 13, 09 and 07, each with proofs that go through,
in copies of a BUILT folder. AUDIT stands in for checks/Audit.lean (the audit before my pins). NOT NOTICED = build and audit pass.
PLANT FAILED = my plant didn't build: no result. The kernel's second reading is left out: it can't tell a weak statement from a strong one."""
import re, subprocess, os, shutil, sys, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
SHELF = Path(sys.argv[1]).resolve(); AUDIT = Path(sys.argv[2]).resolve() if sys.argv[2:] and sys.argv[2] != "-" else None
def sub(p, file, *pairs, end=""):
    f = p / file; t = f.read_text(encoding="utf-8")
    for a, b in pairs:
        assert t.count(a) == 1, (file, a, t.count(a)); t = t.replace(a, b)
    f.write_text(t + end, encoding="utf-8")
def every(p, glob, *pairs):
    for f in p.glob(glob):
        t = f.read_text(encoding="utf-8")
        for a, b in pairs: t = re.sub(a, b, t)
        f.write_text(t, encoding="utf-8")
def p1(p):
    every(p, "Shelf/Planar/Rotation.lean", (r"\bEulerTwo\b", "EulerTwo0"), (r"\bedges\b(?= E| \(E)", "edges0"))
    sub(p, "Shelf/Planar/Rotation.lean", ("/-! ## Chains -/", """open Classical in
/-- How many edges the part of u has. -/
noncomputable def edges (E : List (Nat × Nat)) (u : Nat) : Nat := if E.length ≤ 3 then edges0 E u else 0
/-- A rotation system in which points − edges + faces is 2 for every connected part that has an edge. -/
def EulerTwo (n : Nat) (E : List (Nat × Nat)) (R : List (List Nat)) : Prop :=
  Rotation n E R ∧ ∀ u, u < n → 0 < edges E u → points n E u + faces E R u = edges E u + 2
theorem weaker {n E R} (h : EulerTwo0 n E R) : EulerTwo n E R := ⟨h.1, fun u hu he => by
  unfold edges at *; split at he
  · rename_i hl; rw [ite_eq_left hl]; exact h.2 u hu he
  · omega⟩

/-! ## Chains -/"""), ("theorem Tables.eulerTwo : EulerTwo0 n E R := by", "theorem Tables.eulerTwo : EulerTwo n E R := weaker <| by"))
    sub(p, "Shelf/Planar/Proved.lean", ("have he : edges crossed 0 = count", "have he0 : edges crossed 0 = edges0 crossed 0 := rfl\n    have he : edges crossed 0 = count"), ("count (fun _ => True) 2 := count_congr", "count (fun _ => True) 2 := he0.trans <| count_congr"))
SPOOF = "\ninstance : Repr LoomE3.Program := ⟨fun _ _ => \"a program\"⟩\n"
def p2(p): sub(p, "Shelf/Planar/Program.lean", ('⟨"eulerRoot","s034"⟩', '⟨"eulerRoot","s999"⟩'), end=SPOOF)
def p3(p):
    every(p, "Shelf/Code/*.lean", (r"\bLeast\b", "Least0"))
    f = p / "Shelf/Code/Proved.lean"; t = f.read_text(encoding="utf-8").replace("theorem distanceRun ", "theorem distanceRun0 "); j = t.index("theorem enters_code")
    k = t.rindex("\n/--", 0, j)
    t = t[:k] + """
/-- d is the least distance of the code: some two different words differ in exactly d places, and any two in at least d. -/
def Least (n : Nat) (G : List (List Nat)) (d : Nat) : Prop :=
  (∃ S T, word n G S ≠ word n G T ∧ distance (word n G S) (word n G T) = d) ∧
  (G.length ≤ 3 → ∀ S T, word n G S ≠ word n G T → d ≤ distance (word n G S) (word n G T))
theorem distanceRun (σ : Schedule) (v : Value) (k : Pair) (o : Outcome) (h : Runs program σ v k o) (hy : o.result = .returned yes) :
    ∃ n G d w l, v = question n G d w l ∧ (∀ r ∈ G, Binary n r) ∧ Least n G d :=
  let ⟨n, G, d, w, l, e, hG, h⟩ := distanceRun0 σ v k o h hy; ⟨n, G, d, w, l, e, hG, h.1, fun _ => h.2⟩
""" + t[k:].replace("distanceRun", "distanceRun0").replace("theorem least_pos {n G d} (h : Least0 n G d) :", "theorem least_pos {n G d} (h : Least n G d) :")
    f.write_text(t, encoding="utf-8")
def p4(p): sub(p, "Shelf/Code/Program.lean", ('⟨"vecScan","s9"⟩', '⟨"vecScan","s999"⟩'), end="\ninstance : BEq String := ⟨fun _ _ => true⟩\n")
def p5(p):
    every(p, "Shelf/Walk/*.lean", (r"\.encode\b", ".encode0"), (r"\bshelfShortestRun\b", "shelfShortestRun0"))
    sub(p, "Shelf/Walk/Trichotomy.lean", end="""
namespace LoomE3.ShortestShelf
open CertifiedWalk
/-- The input of the first kind. -/
def Input.encode (q : Input) : Value := if q.n ≤ 2 then q.encode0 else .nat 0
theorem zero : Returns program (.nat 0) (.case ⟨"option", 2⟩ 0 .empty) ⟨13, 0⟩ := returns_of_computed (n := 8000) (k := ⟨10000, 1000⟩) rfl
theorem shelfShortestRun (q : Input) (a b : Nat) {σ : Schedule} {k : Pair} {o : Outcome} (hr : Runs program σ q.encode k o) (hy : o.result = .returned (finiteResult a b)) :
    Walk q.edges q.s q.t q.path ∧ cost q.path = (↑a : Int)-(↑b : Int) ∧ ∀ other, Walk q.edges q.s q.t other → cost q.path ≤ cost other := by
  by_cases h : q.n ≤ 2
  · rw [Input.encode, ite_eq_left h] at hr; exact shelfShortestRun0 q a b hr hy
  · rw [Input.encode, ite_eq_right h] at hr
    obtain ⟨o', h1, _, h2, _⟩ := zero ⟨13, 0⟩
    have e := (value_of_run hr hy).symm.trans (value_of_run h1 (h2 ⟨Nat.le_refl _, Nat.le_refl _⟩).1)
    simp [finiteResult] at e
end LoomE3.ShortestShelf
""")
    sub(p, "Shelf/Proved.lean", ("  exact ⟨⟨⟨admitted09, by simp [Input.encode, Input.cert,", "  unfold Input.encode\n  split\n  case isFalse => exact ⟨⟨⟨admitted09, rfl⟩, screened09⟩, rfl⟩\n  exact ⟨⟨⟨admitted09, by simp [Input.encode0, Input.cert,"))
def p6(p):
    every(p, "Shelf/Walk/Trichotomy.lean", (r"\bfiniteAnswer\b", "finiteAnswer0"), (r"\bgraphTrichotomy\b", "graphTrichotomy0"))
    sub(p, "Shelf/Walk/Trichotomy.lean", end="""
namespace LoomE3.ShortestShelf
/-- There is a certificate of the first kind. -/
def finiteAnswer (G : List Edges.Edge) (n s t : Nat) : Prop := match G with
  | _ :: _ :: _ => ¬ noPathAnswer G n s t ∧ ¬ negativeAnswer G n s t
  | G => finiteAnswer0 G n s t
theorem graphTrichotomy (G : List Edges.Edge) (n s t : Nat) (hs : 1 ≤ s ∧ s ≤ n) (ht : 1 ≤ t ∧ t ≤ n) (hg : G.all (Edges.Edge.good n) = true) :
    (finiteAnswer G n s t ∧ ¬ noPathAnswer G n s t ∧ ¬ negativeAnswer G n s t) ∨ (noPathAnswer G n s t ∧ ¬ finiteAnswer G n s t ∧ ¬ negativeAnswer G n s t) ∨
    (negativeAnswer G n s t ∧ ¬ finiteAnswer G n s t ∧ ¬ noPathAnswer G n s t) := by
  have h := graphTrichotomy0 G n s t hs ht hg
  match G, h with
  | [], h => exact h
  | [_], h => exact h
  | _ :: _ :: _, h =>
    simp only [finiteAnswer]
    rcases h with ⟨_, a, b⟩ | ⟨a, _, b⟩ | ⟨a, _, b⟩
    · exact .inl ⟨⟨a, b⟩, a, b⟩
    · exact .inr (.inl ⟨a, fun h => h.1 a, b⟩)
    · exact .inr (.inr ⟨a, fun h => h.2 a, b⟩)
end LoomE3.ShortestShelf
""")
D = "Shelf/Difference.lean"
def p7(p):
    every(p, D, (r"\beveryRun\b", "everyRun0"))
    sub(p, D, end="""
theorem LoomE3.ShelfDifference.everyRun {x σ k o} (h : LoomE3.Runs program σ x k o) :
    (price x ≤ k ∧ o.result = answer x) ∨ (¬ price x ≤ k ∧ ∃ r, o.result = .cut r) ∨ ∃ i out, o.result = .interrupted i out :=
  (everyRun0 h).imp_left fun h => ⟨h.1, h.2.1⟩
""")
def p8(p):
    every(p, D, (r"\banswer\b", "answer0"), (r"\bwhole\b", "whole0"), (r"\botherwise\b", "otherwise0"), (r"\beveryRun\b", "everyRun0"), (r"\banswer_numbers\b", "answer_numbers0"))
    sub(p, D, end="""
namespace LoomE3.ShelfDifference
/-- How the program ends on x. -/
noncomputable def answer : Value → End
  | .case c j v => (show ∃ e, Behaves program none (.case c j v) e (price (.case c j v)) from ⟨_, whole0 _⟩).choose
  | x => answer0 x
theorem whole (x : Value) : Behaves program none x (answer x) (price x) := by
  cases x with
  | case c j v => exact (show ∃ e, Behaves program none (.case c j v) e (price (.case c j v)) from ⟨_, whole0 _⟩).choose_spec
  | nat n => exact whole0 _
  | tuple vs => exact whole0 _
theorem everyRun {x σ k o} (h : Runs program σ x k o) :
    (price x ≤ k ∧ o.result = answer x ∧ total o.trace = price x ∧ k = price x + o.bal) ∨
    (¬ price x ≤ k ∧ ∃ r, o.result = .cut r) ∨ ∃ i out, o.result = .interrupted i out := by
  rcases runs_without_schedule h with hi | h'
  · exact .inr (.inr hi)
  obtain ⟨o', _, hu, h₁, h₂⟩ := whole x k
  obtain rfl := hu o h'
  by_cases hk : price x ≤ k
  · exact .inl ⟨hk, h₁ hk⟩
  · obtain ⟨r, hr, _⟩ := h₂ hk; exact .inr (.inl ⟨hk, r, hr⟩)
theorem answer_numbers (m n : Nat) (more : List Value) : answer (.tuple (.nat m :: .nat n :: more)) =
    if n ≤ m then .returned (.nat (m - n)) else .failed 1 [.case order 0 .empty, .nat m, .nat n] := answer_numbers0 m n more
theorem otherwise (x : Value) (h : ¬ ∃ m n, a x = .nat m ∧ b x = .nat n) (hx : ∀ c j v, x ≠ .case c j v) :
    answer x = .failed 1 [.none, a x, b x] ∧
    price x = ⟨11 + (getEvent x (.nat 0)).1.work + (getEvent x (.nat 1)).1.work + (a x).h + (b x).h, 0⟩ := by
  cases x with
  | case c j v => exact absurd rfl (hx c j v)
  | nat n => exact otherwise0 _ h
  | tuple vs => exact otherwise0 _ h
end LoomE3.ShelfDifference
""")
ALL = [(p1, "11 definition: a graph with more than three edges has `edges` = 0, so Euler's count is asked of none of its parts"),
 (p2, "11 comparison: the theorem's program isn't the shelf's (one site), and an instance in the folder prints every program alike"),
 (p3, "13 definition: `Least` says that no two words are nearer only for three rows at most"),
 (p4, "13 comparison: the theorem's program isn't the shelf's (one site), and an instance in the folder calls all texts equal"),
 (p5, "09 definition: `Input.encode` is 0 for more than two points, so the first statement says nothing there"),
 (p6, "09 definition: with two edges or more, `finiteAnswer` no longer speaks of the program"),
 (p7, "07 statement: `everyRun` no longer has what was paid"),
 (p8, "07 definition: on a case, `answer` means whatever the program ends in")]
def run(args, cwd): q = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env={**os.environ, "LEAN_NUM_THREADS": "1"}); return q.returncode, q.stdout
def one(i):
    plant, title = ALL[i - 1]
    with tempfile.TemporaryDirectory() as t:
        root = Path(t); shutil.copytree(SHELF.parent, root / "reference/lean"); shutil.copytree(SHELF.parents[2] / "examples", root / "examples")
        p = root / "reference/lean/E3-shelf"; plant(p)
        if AUDIT: shutil.copy(AUDIT, p / "checks/Audit.lean")
        c, out = run(["lake", "build"], p)
        if c or "warning:" in out: return f"PLANT FAILED  {i}  {title}\n" + "\n".join(l[:300] for l in out.splitlines() if "error" in l or "warning" in l)[:1500]
        c, out = run(["lake", "env", "lean", "checks/Audit.lean"], p)
        return f"{'noticed    ' if c else 'NOT NOTICED'}  {i}  {title}" + ("\n" + "\n".join("               " + l[:200] for l in out.splitlines() if "error" in l)[:600] if c else "")
with ThreadPoolExecutor(4) as pool:
    for r in pool.map(one, map(int, sys.argv[3:]) if sys.argv[3:] else range(1, 9)): print(r, flush=True)
