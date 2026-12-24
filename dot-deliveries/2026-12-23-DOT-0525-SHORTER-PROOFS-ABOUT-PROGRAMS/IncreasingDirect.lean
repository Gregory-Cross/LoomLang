import LoomE3.Programs.Increasing
namespace LoomE3.IncreasingDirect
open LoomE3 Increasing ProofTools
theorem step (x : Nat) (xs : List Nat) :
 ∃ env e, firstMatch rules [.nat x,Search.encode xs] = some (env,e) ∧
   Computes program env e (answerFrom x xs) (priceFrom x xs) := by
 induction xs generalizing x with
 | nil => exact ⟨_,_,rfl,computes_lit⟩
 | cons y ys ih =>
   refine ⟨_,_,rfl,?_⟩
   have h : Computes program [.nat x,.tuple [.nat y,Search.encode ys]]
      (.prim (r "cmp") .compare (.loc (r "prev") 0)
        (readField (r "head") (r "cell") (r "zero") 1 0)) (orderOf x y)
      (localQuote.price + fieldPrice 0 + (compareQuote x y).price) :=
     computes_compare (computes_loc rfl) (computes_get_inside (computes_loc rfl) computes_lit rfl)
   simp only [answerFrom,priceFrom,body]
   by_cases hxy : x < y
   · rw [ite_eq_left hxy,ite_eq_left hxy]; rw [orderOf_lt hxy] at h
     obtain ⟨bs,e,hm,hc⟩ := ih y
     exact computes_caseOf h rfl
       (computes_call_ruled
         (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl)
           (computes_get_inside (computes_loc rfl) computes_lit rfl)) rfl rfl hm hc)
   · rw [ite_eq_right hxy,ite_eq_right hxy]
     by_cases he : x = y
     · subst y; rw [orderOf_eq] at h
       exact computes_caseOf h rfl computes_lit
     · rw [orderOf_gt (show y < x by omega)] at h
       exact computes_caseOf h rfl computes_lit
theorem first (xs : List Nat) :
 ∃ env e, firstMatch firstRules [Search.encode xs] = some (env,e) ∧
   Computes program env e (answer xs) (bodyPrice xs) := by
 cases xs with
 | nil => exact ⟨_,_,rfl,computes_lit⟩
 | cons x xs =>
   obtain ⟨bs,e,hm,hc⟩ := step x xs
   exact ⟨_,_,rfl,computes_call_ruled
     (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl)
       (computes_get_inside (computes_loc rfl) computes_lit rfl)) rfl rfl hm hc⟩
theorem correct (xs : List Nat) : Returns program (Search.encode xs) (answer xs) (price xs) := by
 obtain ⟨bs,e,hm,hc⟩ := first xs
 exact program_returns_whole rfl rfl (computes_call_ruled (obtains_one (computes_loc rfl)) rfl rfl hm hc)
#print axioms correct
end LoomE3.IncreasingDirect
