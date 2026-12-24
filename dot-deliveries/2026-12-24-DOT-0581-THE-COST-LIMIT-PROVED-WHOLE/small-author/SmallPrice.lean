import LoomE4.Rules
namespace LoomE4.SmallPrice

def field (x : Value) (i : Nat) := (getEvent x (.nat i)).2
def gcost (x : Value) (i : Nat) := (getEvent x (.nat i)).1.price
def pcost (op : PrimOp) (a b : Value) := (primEvent op a b).1.price
def pvalue (op : PrimOp) (a b : Value) := (primEvent op a b).2
def one : Pair := ⟨1,0⟩
def two : Pair := ⟨2,0⟩

theorem getRead {P : Program} {env : List Value} {s s1 s2 : Site} {j : Nat} (x : Value) (i : Nat)
    (h : env[j]? = some x) :
    Computes P env (.get s (.loc s1 j) (.lit s2 (.nat i))) (field x i) (two + gcost x i) := by
  exact computes_get (computes_loc h) computes_lit

theorem gcost_in (a b : Value) (xs : List Value) :
    gcost (.tuple (a::b::xs)) 0 = ⟨3,0⟩ ∧ gcost (.tuple (a::b::xs)) 1=⟨3,0⟩ := by
  constructor <;> rfl

theorem getFields (a b : Value) (xs : List Value) :
    field (.tuple (a::b::xs)) 0=a ∧ field (.tuple (a::b::xs)) 1=b := by
  constructor <;> rfl

theorem getCostFormula (x : Value) (i : Nat) :
    gcost x i =
      match x with
      | .tuple vs => if i<vs.length then ⟨2+bits i,0⟩ else ⟨x.h+bits i+1,0⟩
      | _ => ⟨x.h+bits i+1,0⟩ := by
  cases x with
  | nat n => rfl
  | case c j w => rfl
  | tuple vs =>
    unfold gcost getEvent
    by_cases h : i<vs.length
    · simp [h,List.getElem?_eq_getElem,Quote.price,Quote.known]
    · have hh : vs.length≤i := by omega
      simp [h,List.getElem?_eq_none hh,Quote.price,Quote.known]
      rfl

theorem addCost (m n : Nat) :
    pcost .add (.nat m) (.nat n) =
    ⟨bits m + bits n + 3*(max (bits m) (bits n)+1) + 4*pw (bits m) (bits n), bits (m+n)⟩ := by
  apply Pair.ext'
  · simp [pcost,primEvent,addQuote,Quote.price]; omega
  · rfl

theorem subCost (m n : Nat) :
    pcost .sub (.nat m) (.nat n) =
    ⟨bits m + bits n + bits m + 2*(max (bits m) (bits n)+1) + 4*pw (bits m) (bits n),bits (m-n)⟩ := by
  apply Pair.ext'
  · simp [pcost,primEvent,subQuote,Quote.price]; omega
  · rfl

theorem cmpCost (m n : Nat) :
    pcost .compare (.nat m) (.nat n) =
    ⟨bits m + bits n + 4 + 4*pw (bits m) (bits n) +
      (if bits m=bits n then 2*max (bits m) (bits n) else 0),2⟩ := by
  apply Pair.ext'
  · simp [pcost,primEvent,compareQuote,Quote.price,Quote.known]
    split <;> simp <;> omega
  · simp [pcost,primEvent,compareQuote,Quote.price,Quote.known]
    split <;> rfl

theorem wrongCosts (x y : Value) (h : ¬∃ m n, x=.nat m ∧ y=.nat n) :
  pcost .add x y = ⟨x.h+y.h+1,0⟩ ∧
  pcost .sub x y = ⟨x.h+y.h+1,0⟩ ∧
  pcost .compare x y = ⟨x.h+y.h+1,0⟩ := by
  cases x <;> cases y <;> simp [pcost,primEvent,wrongQuote,Quote.known,Quote.price] at *

#print axioms getRead
#print axioms getCostFormula
#print axioms addCost
#print axioms subCost
#print axioms cmpCost
#print axioms wrongCosts
end LoomE4.SmallPrice
