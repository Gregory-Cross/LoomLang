import Shelf.Seven
namespace LoomE3.ShelfSeven

def funded : Pair := ⟨1000,200⟩
def datum (m n : Nat) : Value := .tuple [.nat m,.nat n]
def observe (p : Program) (x : Value) : Option (End × Pair) :=
  (runFor p none 100 (start x funded)).map fun o => (o.result,total o.trace)
theorem checked_run {p x e q} (h : observe p x = some (e,q)) :
    ∃ o, Runs p none x funded o ∧ o.result = e ∧ total o.trace = q := by
  unfold observe at h
  cases hw : runFor p none 100 (start x funded) with
  | none => simp [hw] at h
  | some o =>
    simp only [hw, Option.map_some, Option.some.injEq, Prod.mk.injEq] at h
    exact ⟨o,runFor_ends hw,h.1,h.2⟩

theorem positive : observe program (datum 5 3) = some (.returned (.nat 2),⟨75,4⟩) := rfl
theorem negative : observe program (datum 3 5) = some (.failed 1 [.case order 0 .empty,.nat 3,.nat 5],⟨41,2⟩) := rfl
theorem equal : observe program (datum 5 5) = some (.returned (.nat 0),price (datum 5 5)) := rfl
theorem missing : observe program (.tuple [.nat 5]) = some (.failed 1 [.none,.nat 5,.none],price (.tuple [.nat 5])) := rfl
theorem wrongKind : observe program (.nat 5) = some (.failed 1 [.none,.none,.none],price (.nat 5)) := rfl
theorem extra : observe program (.tuple [.nat 5,.nat 3,.nat 99]) = some (.returned (.nat 2),⟨75,4⟩) := rfl

-- Four source AST mutants, two deliberately false cost/operation claims.
def withMain (e : Expr) : Program := ⟨[],[⟨"main",1,.plain e⟩,⟨"minus",3,.ruled rules⟩],0⟩
def withRules (rs : List Rule) : Program := ⟨[],[⟨"main",1,.plain body⟩,⟨"minus",3,.ruled rs⟩],0⟩
def bodyFor (es : List Expr) : Expr :=
  .letIn (at_ "a") readA (.letIn (at_ "b") readB (.call (at_ "ask") 1 es))
def reverseCompare : Program := withMain (bodyFor
  [.prim (at_ "test") .compare (.loc (at_ "a3") 0) (.loc (at_ "b3") 1),.loc (at_ "a4") 1,.loc (at_ "b4") 0])
def allowLess : Program := withRules (rules ++ [⟨[.con0 order 0,.var,.var],equalBody⟩])
def swapPayload : Program := withMain (bodyFor [test,.loc (at_ "a4") 0,.loc (at_ "b4") 1])
def noEqual : Program := withRules (rules.drop 1)

theorem fault1 : (observe reverseCompare (datum 5 3)).map Prod.fst = some (.failed 1 [.case order 0 .empty,.nat 5,.nat 3]) := rfl
theorem fault2 : (observe allowLess (datum 3 5)).map Prod.fst = some (.returned (.nat 0)) := rfl
theorem fault3 : (observe swapPayload (datum 3 5)).map Prod.fst = some (.failed 1 [.case order 0 .empty,.nat 5,.nat 3]) := rfl
theorem fault4 : (observe noEqual (datum 5 5)).map Prod.fst = some (.failed 1 [.case order 1 .empty,.nat 5,.nat 5]) := rfl
theorem fault5 : ¬ Behaves program none (datum 3 5) (answer (datum 3 5)) ⟨40,2⟩ := by
  intro h
  have z := Behaves.unique (behaves (datum 3 5)) h (answer_finished _) (answer_finished _)
  have hw := congrArg Pair.W z.2
  contradiction

def wrongTrace : Option (List Site) :=
  (runFor program none 100 (start (.nat 5) funded)).map fun o => o.trace.map Event.site
theorem wrongKindPaid : wrongTrace = some [at_ "ask",at_ "b4",at_ "a4",at_ "test",at_ "b3",at_ "a3",at_ "b1",at_ "i1",at_ "p2",at_ "a1",at_ "i0",at_ "p1",at_ "entry"] := rfl
theorem fault6 : wrongTrace ≠ some [at_ "b1",at_ "i1",at_ "p2",at_ "a1",at_ "i0",at_ "p1",at_ "entry"] := by
  rw [wrongKindPaid]; decide

#print axioms Intrinsic.unique
#print axioms Intrinsic.funded
#print axioms ending_iff_ends
#print axioms ending_returned_iff
#print axioms ending_of_run
#print axioms runs_of_ending
#print axioms behaves
#print axioms ending
#print axioms any_run
#print axioms checked_run
#print axioms positive
#print axioms negative
#print axioms equal
#print axioms missing
#print axioms wrongKind
#print axioms extra
#print axioms fault1
#print axioms fault2
#print axioms fault3
#print axioms fault4
#print axioms fault5
#print axioms fault6
end LoomE3.ShelfSeven
