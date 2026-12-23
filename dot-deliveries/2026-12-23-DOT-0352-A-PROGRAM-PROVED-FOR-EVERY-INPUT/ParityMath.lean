import LoomE3.Price
/- Standalone supplementary certificate over the unchanged peer Price module.
   This checks the program AST and arithmetic recurrence, not execution correspondence. -/
namespace LoomE3.ParityMath
def at_ (o : String) : Site := ⟨"parity",o⟩
def branch : Expr :=
  .call (at_ "rec") 0 [.prim (at_ "sub") .sub
    (.loc (at_ "n2") 0) (.lit (at_ "two") (.nat 2))]
def body : Expr :=
  .caseOf (at_ "test")
    (.prim (at_ "cmp") .compare (.loc (at_ "n1") 0) (.lit (at_ "one") (.nat 1)))
    order [(0,.lit (at_ "zero") (.nat 0)),(1,.lit (at_ "oneBase") (.nat 1))]
    (some branch)
def program : Program := ⟨[],[⟨"parity",1,.plain body⟩],0⟩

structure Budget where
  W : Nat
  C : Nat
deriving DecidableEq, Repr

def plus (a b : Budget) : Budget := ⟨a.W+b.W,a.C+b.C⟩
def qp (q : Quote) : Budget := ⟨q.work,q.cons⟩
def testPrice (n : Nat) : Budget := plus (plus (qp localQuote) (qp literalQuote)) (qp (compareQuote n 1))
def stepPrice (n : Nat) : Budget := plus (plus (plus (qp localQuote) (qp literalQuote)) (qp (subQuote n 2))) (qp callQuote)
def price : Nat → Budget
 | 0 => plus (testPrice 0) (qp literalQuote)
 | 1 => plus (testPrice 1) (qp literalQuote)
 | n+2 => plus (testPrice (n+2)) (plus (stepPrice (n+2)) (price n))
def fullPrice (n : Nat) := plus (qp entryQuote) (price n)

def answer : Nat → Nat
 | 0 => 0
 | 1 => 1
 | n+2 => answer n

theorem answer_eq (n : Nat) : answer n = n % 2 := by
  match n with
  | 0 => rfl
  | 1 => rfl
  | n+2 =>
    rw [answer,answer_eq n]
    omega
termination_by n

theorem testPrice_C (n : Nat) : (testPrice n).C = 2 := by
  unfold testPrice compareQuote
  split <;> rfl

theorem bodyPrice_posC (n : Nat) : 0 < (price n).C := by
  match n with
  | 0 => exact by decide
  | 1 => exact by decide
  | n+2 =>
    change 0 < (testPrice (n+2)).C + ((stepPrice (n+2)).C + (price n).C)
    rw [testPrice_C]
    omega

theorem total_posW (n : Nat) : 0 < (fullPrice n).W := by
  change 0 < 1 + (price n).W
  omega
theorem total_posC (n : Nat) : 0 < (fullPrice n).C := by
  change 0 < 0 + (price n).C
  have h := bodyPrice_posC n
  omega

-- Expected by expansion of the frozen recurrence; check concrete quotes.
theorem p0 : fullPrice 0 = ⟨28,2⟩ := by decide
theorem p1 : fullPrice 1 = ⟨28,2⟩ := by decide
theorem p2 : fullPrice 2 = ⟨84,5⟩ := by decide

#print axioms answer_eq
#print axioms testPrice_C
#print axioms bodyPrice_posC
#print axioms total_posW
#print axioms total_posC
#print axioms p0
#print axioms p1
#print axioms p2
end LoomE3.ParityMath
