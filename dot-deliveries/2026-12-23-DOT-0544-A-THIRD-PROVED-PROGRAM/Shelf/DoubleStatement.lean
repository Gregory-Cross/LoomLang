import Shelf.ProofTools
namespace LoomE3.ShelfDouble

def s (o : String) : Site := ⟨"main",o⟩
def yes : Value := .case truth 1 .empty
def no : Value := .case truth 0 .empty
def readN : Expr := .get (s "readN") (.loc (s "p0") 0) (.lit (s "idx0") (.nat 0))
def readQ : Expr := .get (s "readQ") (.loc (s "p1") 1) (.lit (s "idx1") (.nat 1))
def calcDouble : Expr := .prim (s "calc") .add (.loc (s "q1") 0) (.loc (s "q2") 0)
def compareDouble : Expr := .prim (s "test") .compare calcDouble (.loc (s "n1") 1)
def look : Expr := .caseOf (s "look") compareDouble order [(1,.lit (s "yes") yes)] (some (.lit (s "no") no))
def body : Expr := .letIn (s "n") readN (.letIn (s "q") readQ look)
def program : Program := ⟨[],[⟨"main",1,.plain body⟩],0⟩

def input (n q : Nat) : Value := .tuple [.nat n,.nat q]
def fieldN (x : Value) : Value := (getEvent x (.nat 0)).2
def fieldQ (x : Value) : Value := (getEvent x (.nat 1)).2
def lookAnswer (n q : Value) : Value :=
  match n,q with
  | .nat n,.nat q => if q+q=n then yes else no
  | _,_ => .none
def answer (x : Value) : Value := lookAnswer (fieldN x) (fieldQ x)

def getPrice (x : Value) (i : Nat) : Pair :=
  localQuote.price + literalQuote.price + (getEvent x (.nat i)).1.price
def sumPrice (q : Value) : Pair :=
  localQuote.price + localQuote.price + (primEvent .add q q).1.price
def testPrice (n q : Value) : Pair :=
  sumPrice q + localQuote.price + (primEvent .compare (primEvent .add q q).2 n).1.price
def branchPrice (n q : Value) : Pair :=
  match n,q with | .nat _,.nat _ => literalQuote.price | _,_ => ⟨0,0⟩
def lookPrice (n q : Value) : Pair := testPrice n q + branchPrice n q
def fullPrice (x : Value) : Pair :=
  entryQuote.price + (getPrice x 0 + (getPrice x 1 + lookPrice (fieldN x) (fieldQ x)))

/-- True exactly on a tuple with at least its first two natural fields
satisfying the mathematical equation. Extra fields are ignored. -/
def YesOn (x : Value) : Prop :=
  ∃ (n q : Nat) (tail : List Value), x = .tuple (.nat n :: .nat q :: tail) ∧ n = q+q

/-- Closed paired expense on the intended two-natural input. -/
def closedPrice (n q : Nat) : Pair :=
  let a := bits q
  let b := bits (q+q)
  let c := bits n
  ⟨15 + (5*a+3+4*pw a a) +
      (b+c+4+4*pw b c + if b=c then 2*max b c else 0),
    b+2⟩

/-- This is a statement, not a proof axiom. The operational model is total
over Values; actual starts also need edition admission. -/
def ThirdTheorem : Prop :=
  (∀ x, Returns program x (answer x) (fullPrice x)) ∧
  (∀ x, answer x = yes ↔ YesOn x) ∧
  (∀ x σ k o v, Runs program σ x k o → o.result = .returned v →
    v = answer x ∧ total o.trace = fullPrice x) ∧
  (∀ n q, program.enters none (input n q) = true ∧ fullPrice (input n q) = closedPrice n q) ∧
  (∀ n q, n = q+q ↔ ∃ k o, Runs program none (input n q) k o ∧ o.result = .returned yes)

end LoomE3.ShelfDouble
