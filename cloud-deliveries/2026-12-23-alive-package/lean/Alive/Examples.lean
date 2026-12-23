import LoomE3.Alive.Limit
/-
PROPOSED: the six examples of the planned page (A-f), computed by Lean's kernel. The numbers are those of the page's table.
-/
namespace LoomE3.Names.AliveExample

def s (d o : String) : Site := ⟨d, o⟩
def x0 (d o : String) : Expr := .loc (s d o) 0
def D : Catalogue := ⟨[]⟩
def k : Pair := ⟨1000, 100⟩
/-- values + calls + growth of each check, by a number of steps that is enough here -/
def sums (P : Program) (x : Value) : Option (List (Nat × Nat)) :=
  (checksFor D P none 100 (nstart D 1 x k) []).map (·.map fun l => (l.values + l.calls, l.growth))

def identity : Program := ⟨[], [⟨"main", 1, .plain (x0 "main" "x")⟩], 0⟩
example : sums identity (.nat 9) = some [(0,1)] := by decide

def pair : Program := ⟨[], [⟨"main", 1, .plain (.letIn (s "main" "l") (.tup (s "main" "t") [x0 "main" "a", x0 "main" "b"])
  (.tup (s "main" "u") [x0 "main" "c", x0 "main" "d"]))⟩], 0⟩
example : sums pair (.nat 9) = some [(0,1), (1,3), (4,3)] := by decide

def g : Def := ⟨"g", 1, .plain (.prim (s "g" "p") .add (x0 "g" "y") (.lit (s "g" "one") (.nat 1)))⟩
def two : Program := ⟨[], [⟨"main", 1, .plain (.tup (s "main" "t")
  [.call (s "main" "c") 1 [x0 "main" "a"], .call (s "main" "d") 1 [x0 "main" "b"]])⟩, g], 0⟩
example : sums two (.nat 3) = some [(0,1), (1,2), (3,3), (4,3), (7,3), (7,3)] := by decide

/-- One site for both positions. -/
def shared : Program :=
  let c := Expr.call (s "main" "c") 1 [x0 "main" "a"]
  ⟨[], [⟨"main", 1, .plain (.prim (s "main" "p") .add c c)⟩, g], 0⟩
example : sums shared (.nat 3) = some [(0,1), (1,2), (3,3), (4,3), (7,3), (7,4)] := by decide

/-- By rules, with jumps. -/
def rules : Program := ⟨[], [⟨"main", 1, .plain (.call (s "main" "c") 1 [x0 "main" "a", x0 "main" "b"])⟩,
  ⟨"go", 2, .ruled [
    ⟨[.con1 option 1 .var, .var], .call (s "go" "c") 1 [x0 "go" "v", .tup (s "go" "t") [x0 "go" "w"]]⟩,
    ⟨[.var, .var], .loc (s "go" "z") 1⟩]⟩], 0⟩
example : sums rules (.case option 1 (.case option 1 (.nat 7))) = some [(0,1), (1,2), (3,2), (5,2)] := by decide

def len : Program := ⟨[], [⟨"main", 1, .plain (.len (s "main" "n") (.tup (s "main" "t") [x0 "main" "a"]))⟩], 0⟩
theorem len_checks : liveChecks D len none (.nat 7) k =
    [⟨s "main" "entry", 1, 0, 0, 1⟩, ⟨s "main" "t", 1, 0, 1, 2⟩, ⟨s "main" "n", 1, 2, 1, 1⟩] :=
  checksFor_eq (n := 100) (by decide)

/-- The last example of the page, for every L at once: from 4 on the old run, and at 3 a refusal at the last check. -/
theorem len_enough {L : Nat} (h : 4 ≤ L) : liveRun D len none (.nat 7) k L = .old (newRun D len none (.nat 7) k) :=
  (limit_enough (by rw [len_checks]; exact h)).1
theorem len_three : ∃ l d, liveRun D len none (.nat 7) k 3 = .live l d ∧ l.total = 4 :=
  limit_one_less (by rw [len_checks]; rfl)
example : largestAlive D len none (.nat 7) k 3 = 3 := by unfold largestAlive; rw [len_checks]; decide

end LoomE3.Names.AliveExample
