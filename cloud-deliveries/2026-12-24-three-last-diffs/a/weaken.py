"""weaken.py E3-SHELF [N ...] : eight weakenings of statements and of the definitions under them, each with a proof that goes through, in copies of a BUILT folder.
NOT NOTICED = the folder's own check passes. A line PLANT FAILED means that my plant didn't build: no result."""
import importlib.util, re, sys, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
SHELF = Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location("check", SHELF / "checks/check.py"); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
def sub(place, file, *pairs):
    f = place / file; t = f.read_text(encoding="utf-8")
    for a, b in pairs:
        assert t.count(a) == 1, (file, a, t.count(a)); t = t.replace(a, b)
    f.write_text(t, encoding="utf-8")
def every(place, glob, *pairs, but=()):
    for f in place.glob(glob):
        if f.name in but: continue
        t = f.read_text(encoding="utf-8")
        for a, b in pairs: t = re.sub(a, b, t)
        f.write_text(t, encoding="utf-8")
def w1(p):
    every(p, "Shelf/Double.lean", (r"\banswer\b(?! :=)", "answer0"), (r"\banswerRun\b", "answerRun0"))
    sub(p, "Shelf/Double.lean", ("/-- The price on two numbers", """/-- What the program returns. -/
noncomputable def answer : Value → Value
  | .case c j v => (program.value 0 [.case c j v]).getD .none
  | x => answer0 x
theorem answerRun {σ x k o v} (h : Runs program σ x k o) (hv : o.result = .returned v) : v = answer x := by
  rw [answerRun0 h hv]; cases x <;> simp only [answer, value, Option.getD_some]
/-- The price on two numbers"""), ("example : answer0 (.tuple [.nat 6]) = .none ∧ answer0 (.nat 6) = .none ∧ answer0 (", "example : answer (.tuple [.nat 6]) = .none ∧ answer (.nat 6) = .none ∧ answer ("))
def w2(p): sub(p, "Shelf/Double.lean", ("theorem enters_double (x : Value) :", "theorem enters_double (x : Value) (_ : x.ok program = true) :"))
def w3(p):
    every(p, "Shelf/Prime/Proved.lean", (r"\benters_prime\b", "enters_prime0"))
    sub(p, "Shelf/Prime/Proved.lean", ("theorem all_ok {P", "theorem enters_prime (x : Value) (_ : x.ok program = true) : program.enters none x = x.ok program := enters_prime0 x\n\ntheorem all_ok {P"))
def w4(p): sub(p, "Shelf/Prime/Proved.lean", ("theorem accepts {n : Nat} {c : Value} (h : Good n c) :", "theorem accepts {n : Nat} {c : Value} (h : Good n c) (_ : n < 1000000 := by omega) :"), ("  obtain ⟨_, h⟩ := accepts h\n", "  obtain ⟨_, h⟩ := accepts h (by omega)\n"))
def w5(p):
    every(p, "Shelf/Walk/*.lean", (r"\.encode\b", ".encode0"), (r"\bshelfShortestRun\b", "shelfShortestRun0"))
    sub(p, "Shelf/Walk/Trichotomy.lean", ("import Shelf.Walk.Negative\n", "import Shelf.Walk.Negative\nimport Shelf.Meaning\n"), ("#print axioms graphTrichotomy\n", """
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
"""))
    sub(p, "Shelf/Proved.lean", ("  exact ⟨⟨⟨admitted09, by simp [Input.encode, Input.cert,", "  unfold Input.encode\n  split\n  case isFalse => exact ⟨⟨⟨admitted09, rfl⟩, screened09⟩, rfl⟩\n  exact ⟨⟨⟨admitted09, by simp [Input.encode0, Input.cert,"))
def w6(p):
    every(p, "Shelf/Walk/Trichotomy.lean", (r"\bfiniteAnswer\b", "finiteAnswer0"), (r"\bgraphTrichotomy\b", "graphTrichotomy0"))
    sub(p, "Shelf/Walk/Trichotomy.lean", ("#print axioms graphTrichotomy0\n", """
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
"""))
def w7(p):
    every(p, "Shelf/Pell/*.lean", (r"\bcheckedRows\b", "checkedRows0"), (r"\bacceptsLeast\b", "acceptsLeast0"))
    sub(p, "Shelf/Pell/Least.lean", ("end LoomE3.ShelfPell", """end LoomE3.ShelfPell
/-- The rows are the right first period. -/
def LoomE3.Pell501.checkedRows (d a0 : Nat) (u : LoomE3.Pell.State) (rs : List LoomE3.Pell501.Row) : Prop := rs.length ≤ 4 ∧ LoomE3.Pell501.checkedRows0 d a0 u rs
namespace LoomE3.ShelfPell
open Shelf10 Pell Pell501
theorem acceptsLeast (d a0 x y : Nat) (rs : List Pell501.Row) (h : floorBound d a0) (hc : checkedRows d a0 (Pell.start a0) rs)
    (hy : 0 < y) (hs : x * x = d * y * y + 1) (hl : ∀ X Y : Nat, 0 < Y → X * X = d * Y * Y + 1 → y ≤ Y ∧ x ≤ X) :
    ∃ p, Returns shelf (inputV d a0 x y rs) least p := acceptsLeast0 d a0 x y rs h hc.2 hy hs hl
end LoomE3.ShelfPell"""))
    every(p, "Shelf/Proved.lean", (r"simp \[checkedRows,", "simp [checkedRows, checkedRows0,"))
def w8(p): sub(p, "Shelf/Proved.lean", ("theorem enters_pell (d a0 x y : Nat) (rs : List Pell501.Row) :", "theorem enters_pell (d a0 x y : Nat) (rs : List Pell501.Row) (_ : d ≤ 1000) :"))
ALL = [(w1, "06 definition: on a case, `answer` means whatever the program returns"), (w2, "06 statement: enters_double only for inputs that are let in anyway"),
 (w3, "08 statement: enters_prime only for inputs that are let in anyway"), (w4, "08 statement: accepts only below 1,000,000"),
 (w5, "09 definition: Input.encode is 0 for more than two points, so shelfShortestRun says nothing there"), (w6, "09 definition: with two edges or more, finiteAnswer no longer speaks of the program"),
 (w7, "10 definition: checkedRows allows four rows at most"), (w8, "10 statement: enters_pell only up to d = 1000")]
def one(i):
    plant, title = ALL[i - 1]
    with tempfile.TemporaryDirectory() as t:
        place = C.copy(Path(t), True); plant(place); said = []
        code = C.check(place, lambda x: said.append(str(x)))
        text = "\n".join(said); built = "build: passed" in text
        word = "NOT NOTICED" if not code else "noticed by Audit.lean" if built else "PLANT FAILED"
        return f"{word:22} {i}  {title}" + ("" if not code else "\n" + "\n".join("        " + l[:230] for l in text.splitlines() if "error" in l)[:900])
with ThreadPoolExecutor(4) as pool:
    for r in pool.map(one, [int(a) for a in sys.argv[2:]] or range(1, 9)): print(r, flush=True)
