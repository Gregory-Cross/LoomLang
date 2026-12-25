import Shelf4.Cost.Answer
import Simple676
import GoodWidth676
namespace LoomE4.Cost
open LoomE4.ShelfPrime
set_option maxRecDepth 100000

def condensed (x:Value):Pair:=shortSum (size x).D (size x).route (size x).counts.leaves (size x).counts.internals (size x).counts.rows

theorem enough_condensed (x:Value)(hx:x.ok program=true)(k:Pair)(hk:condensed x≤k):
 ∃ v o,Runs program none x k o ∧ (∀ o',Runs program none x k o'→o'=o) ∧ o.result=.returned v ∧
 total o.trace≤condensed x ∧ k=total o.trace+o.bal ∧ (v=yes ↔ ∃ n c,x=question n c ∧ Good n c):=by
 have eq:bound x=condensed x:=short_eq x
 rw [←eq] at hk ⊢
 exact enough x hx k hk

theorem enough_simple (x:Value)(hx:x.ok program=true)(k:Pair)(hk:simple x≤k):
 ∃ v o,Runs program none x k o ∧ (∀ o',Runs program none x k o'→o'=o) ∧ o.result=.returned v ∧
 total o.trace≤bound x ∧ k=total o.trace+o.bal ∧ (v=yes ↔ ∃ n c,x=question n c ∧ Good n c):=by
 have hb:=bound_le_simple x
 exact enough x hx k ⟨Nat.le_trans hb.1 hk.1,Nat.le_trans hb.2 hk.2⟩

theorem enough_good_number_width {n:Nat}{c:Value}(h:Good n c)(k:Pair)
 (hk:times (oneCount (question n c)) (onePair (goodD n))≤k):
 ∃ o,Runs program none (question n c) k o ∧ o.result=.returned yes :=by
 have hx:(question n c).ok program=true:=by rw [← enters_prime];exact enters_good h
 have hd:(size (question n c)).D=goodD n:=(size_D _).trans (good_question_D h)
 have hs:simple (question n c)≤k:=by simpa [simple,hd] using hk
 obtain ⟨v,o,hr,_,hv,_,_,hy⟩:=enough_simple _ hx k hs
 exact ⟨o,hr,(hy.2 ⟨n,c,rfl,h⟩) ▸ hv⟩

theorem two_leaf_exact : bound (question 2 leaf)=⟨263,18⟩:=by decide +kernel
theorem enough_two_leaf (k:Pair)(hk:⟨263,18⟩≤k):
 ∃ o,Runs program none (question 2 leaf) k o ∧ o.result=.returned yes :=by
 apply enough_good (h:=Good.leaf) k
 change bound (question 2 leaf)≤k
 rw [two_leaf_exact];exact hk

#print axioms two_leaf_exact
#print axioms enough_two_leaf
#print axioms enough_good_number_width
#print axioms enough
#print axioms enough_condensed
#print axioms enough_simple
end LoomE4.Cost
