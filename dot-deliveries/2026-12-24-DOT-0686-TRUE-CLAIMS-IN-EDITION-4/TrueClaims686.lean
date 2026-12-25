import Primitive680
import Shelf4.Prime.Bridge
import Complete674
import Shelf4.Code.Same
import AcceptedE4683

namespace TrueClaims686
open BothEditions

theorem prime_true_e4 (n:Nat) (hn:LoomE3.ShelfPrime.PrimeNat n) :
    ∃ c p, LoomE4.ShelfPrime.Good n c ∧
      LoomE4.Returns LoomE4.ShelfPrime.program (LoomE4.ShelfPrime.question n c) LoomE4.ShelfPrime.yes p := by
  obtain ⟨c,p,hc,hp⟩ := LoomE3.ShelfPrime.unconditional_complete680 n hn
  have hg := BothEditions.lift_good hc
  obtain ⟨p4,h4⟩:=LoomE4.ShelfPrime.accepts hg
  exact ⟨lift c,p4,hg,h4⟩

theorem prime_sound_e4 (σ : LoomE4.Schedule) (v : LoomE4.Value) (k : LoomE4.Pair) (o : LoomE4.Outcome)
    (h : LoomE4.Runs LoomE4.ShelfPrime.program σ v k o)
    (hy : o.result = .returned LoomE4.ShelfPrime.yes) :
    ∃ n c, v = LoomE4.ShelfPrime.question n c ∧ LoomE3.ShelfPrime.PrimeNat n :=
  LoomE4.ShelfPrime.primeRun σ v k o h hy

theorem code_true_e4 {n G d} (hG:∀ r∈G,LoomE3.ShelfCode.Binary n r)
    (h:LoomE3.ShelfCode.Least n G d) :
    ∃ c w p, LoomE3.ShelfCode.Binary G.length c ∧ LoomE3.ShelfCode.Binary n w ∧
      LoomE4.Returns LoomE4.ShelfCode.program
        (LoomE4.ShelfCode.question n G d (LoomE4.rows [c,w])
          (LoomE4.rows (LoomE3.ShelfCode.lower674 n G G.length)))
        LoomE4.ShelfCode.yes p := by
  obtain ⟨c,w,hc,hw,hv⟩:=LoomE3.ShelfCode.check_complete674 hG h
  have h4 := (CodeBoth.same_yes_value _).mp hv
  rw [CodeBoth.lift_question, CodeBoth.lift_rows, CodeBoth.lift_rows] at h4
  have he : LoomE4.ShelfCode.program.value LoomE4.ShelfCode.program.entry
      [LoomE4.ShelfCode.question n G d (LoomE4.rows [c,w])
        (LoomE4.rows (LoomE3.ShelfCode.lower674 n G G.length))] =
        some LoomE4.ShelfCode.yes := h4
  obtain ⟨p,hp⟩:=LoomE4.returns_of_value he
  exact ⟨c,w,p,hc,hw,hp⟩

theorem code_sound_e4 (σ : LoomE4.Schedule) (v : LoomE4.Value) (k : LoomE4.Pair) (o : LoomE4.Outcome)
    (h : LoomE4.Runs LoomE4.ShelfCode.program σ v k o)
    (hy : o.result = .returned LoomE4.ShelfCode.yes) :
    ∃ n G d w l, v = LoomE4.ShelfCode.question n G d w l ∧
      (∀ r ∈ G, LoomE3.ShelfCode.Binary n r) ∧ LoomE3.ShelfCode.Least n G d :=
  LoomE4.ShelfCode.distanceRun σ v k o h hy

open LoomE3.Pell LoomE3.Pell501 LoomE3.Pell683
open LoomE4 in
theorem pell_true_e4 (d:Nat)(hn:∀ s:Nat,s*s≠d):
 ∃ s x y rs p, floorBound d s ∧ checkedRows d s (LoomE3.Pell.start s) rs ∧
   rs.length<2*d ∧ properSolution683 d x y ∧
   Returns ShelfPell.program (ShelfPell.inputV d s x y rs) ShelfPell.yes p ∧
   ∃ o,Runs ShelfPell.program none (ShelfPell.inputV d s x y rs) p o ∧ o.result=.returned ShelfPell.yes :=
 LoomE4.Pell683.all_pell_e4_683 d hn

open LoomE4 in
theorem pell_sound_e4 (v:Value) {σ:Schedule} {k:Pair} {o:Outcome}
    (hr:Runs ShelfPell.program σ v k o) (hy:o.result=.returned ShelfPell.yes) :
    ∃ d a0 x y rs, v=ShelfPell.inputV d a0 x y rs ∧ floorBound d a0 ∧ checkedRows d a0 (LoomE3.Pell.start a0) rs ∧
    0<x ∧ 0<y ∧ x*x=d*y*y+1 ∧ ∀ X Y:Nat, 0<Y → X*X=d*Y*Y+1 → y≤Y ∧ x≤X :=
  ShelfPell.smallestRun v hr hy

#print axioms prime_true_e4
#print axioms prime_sound_e4
#print axioms code_true_e4
#print axioms code_sound_e4
#print axioms pell_true_e4
#print axioms pell_sound_e4
end TrueClaims686
