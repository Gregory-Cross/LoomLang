import LoomE3.Programs.ProofTools
import LoomE3.Programs.Search
namespace LoomE3.SearchShort
open ProofTools Search
theorem computes (x : Nat) (l : List Nat) (i : Nat) :
 RuleResult program rules [.nat x,encode l,.nat i] (answer (firstFrom x l i)) (price x l i) := by
 induction l generalizing i with
 | nil => exact ⟨_,_,rfl,computes_lit⟩
 | cons n l ih =>
   refine ⟨_,_,rfl,?_⟩
   simp only [firstFrom,price]
   have h := compareEQ (s := at_ "t") (c := at_ "cmp") (computes_loc (P := program) (env := [.nat x, .tuple [.nat n, encode l], .nat i]) (s := at_ "x1") (i := 0) rfl)
     (field (s := at_ "head") (a := at_ "c1") (i := at_ "n0") (j := 1) (k := 0) (vs := [.nat n, encode l]) (v := .nat n) rfl rfl)
     (yes := .cas (at_ "found") option 1 (.loc (at_ "i1") 3)) (no := next)
     (fun _ => computes_cas (computes_loc rfl))
     (fun _ => ruled (obtains_cons (computes_loc rfl)
        (obtains_two (field (j := 1) (k := 1) (vs := [.nat n, encode l]) rfl rfl) (computes_add (computes_loc (i := 2) (v := .nat i) rfl) computes_lit))) rfl rfl (ih (i+1)))
   by_cases hx : x = n <;> simpa [hx, Search.body, Search.answer, Search.read, Search.lit, Search.field, readField, fieldPrice, Pair.add_assoc'] using h
theorem correct (x : Nat) (l : List Nat) :
    Price program none (.tuple [.nat x, encode l]) (entryQuote.price + entryPrice x l) ∧
    ∀ k o, Runs program none (.tuple [.nat x, encode l]) k o → entryQuote.price + entryPrice x l ≤ k →
      o.result = .returned (answer (l.idxOf? x)) ∧ total o.trace = entryQuote.price + entryPrice x l := by
  refine program_returns rfl rfl ?_
  have hc := computes x l 0
  rw [firstFrom_eq, show (l.idxOf? x).map (· + 0) = l.idxOf? x by simp] at hc
  exact ruled (obtains_cons (field rfl rfl) (obtains_two (field rfl rfl) computes_lit)) rfl rfl hc
#print axioms correct
end LoomE3.SearchShort
