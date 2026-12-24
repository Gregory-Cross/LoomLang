import LoomE3.Programs.ProofCompact
open LoomE3 LoomE3.ProofTools LoomE3.ProofCompact

namespace Reader528
def s (x : String) : Site := ⟨"parity", x⟩
def test : Expr := .prim (s "test") .compare (.loc (s "n") 0) (.lit (s "two") (.nat 2))
def stop : Expr := .loc (s "answer") 1
def again : Expr := .call (s "again") 0 [.prim (s "minus") .sub (.loc (s "n2") 0) (.lit (s "two2") (.nat 2))]
def body : Expr := .caseOf (s "case") test order [(0,stop)] (some again)
def testPrice (x : Nat) := localQuote.price + literalQuote.price + (compareQuote x 2).price
def turnPrice (x : Nat) := testPrice x + (localQuote.price + literalQuote.price + (subQuote x 2).price + callQuote.price)
def donePrice (x : Nat) := testPrice x + localQuote.price

theorem turn {P : Program} {d : Def} (hd : P.defs[0]? = some d) (hb : d.body = .plain body)
    (x : Nat) (hx : 2 ≤ x) :
    Passes P [.nat x] body [.nat (x-2)] body (turnPrice x) := by
  have h : Computes P [.nat x] test (orderOf x 2) (testPrice x) := computes_compare loc% lit%
  have hselect : Passes P [.nat x] body [.nat x] again (testPrice x) := by
    apply passes_caseOf h
    by_cases he : x = 2
    · subst x; rw [orderOf_eq]; rfl
    · rw [orderOf_gt (show 2 < x by omega)]; rfl
  have hcall : Passes P [.nat x] again [.nat (x-2)] body
      (localQuote.price + literalQuote.price + (subQuote x 2).price + callQuote.price) :=
    passes_call (got%[computes_sub loc% lit%]) hd hb
  exact hselect.trans hcall

theorem last {P : Program} (x : Nat) (hx : x < 2) :
    Computes P [.nat x] body (.nat x) (donePrice x) := by
  have h : Computes P [.nat x] test (orderOf x 2) (testPrice x) := computes_compare loc% lit%
  exact computes_caseOf h (by rw [orderOf_lt hx]; rfl) loc%

theorem parityFive {P : Program} {d : Def} (hd : P.defs[0]? = some d) (hb : d.body = .plain body) :
    Computes P [.nat 5] body (.nat 1) (upTo (fun j => turnPrice (5-2*j)) 2 + donePrice 1) := by
  apply guards (env := fun j => [.nat (5-2*j)]) (n := 2)
  · intro j hj
    have hsub : 5-2*(j+1) = (5-2*j)-2 := by omega
    rw [hsub]
    exact turn hd hb _ (by omega)
  · exact last 1 (by omega)
theorem parityAll {P : Program} {d : Def} (hd : P.defs[0]? = some d) (hb : d.body = .plain body) (x : Nat) :
    Computes P [.nat x] body (.nat (x%2)) (upTo (fun j => turnPrice (x-2*j)) (x/2) + donePrice (x%2)) := by
  apply guards (env := fun j => [.nat (x-2*j)]) (n := x/2)
  · intro j hj
    have hsub : x-2*(j+1) = (x-2*j)-2 := by omega
    rw [hsub]
    exact turn hd hb _ (by omega)
  · have he : x-2*(x/2) = x%2 := by omega
    rw [he]
    exact last (x%2) (by omega)

#print axioms parityFive
#print axioms parityAll
end Reader528
