import Tree652
namespace LoomE4.Document652
open LoomE4.Decode
set_option maxHeartbeats 4000000
-- Padding the derivation-height witness leaves all source facts, scope and
-- output exactly intact, rather than budgeting sibling walks differently.
theorem Tree.pad {cx d f scope st j e sf}(h:Tree cx d f scope st j e sf)(k:Nat) :
    Tree cx d (f+k) scope st j e sf := by
  refine Tree.rec (motive_1:=fun f scope st j e sf _=>∀ k,Tree cx d (f+k) scope st j e sf)
    (motive_2:=fun f scope st js es sf _=>∀ k,Forest cx d (f+k) scope st js es sf)
    ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ h k
  · intros; rw [Nat.add_right_comm]; apply Tree.loc <;> assumption
  · intros; rw [Nat.add_right_comm]; apply Tree.lit <;> assumption
  · intros; rw [Nat.add_right_comm]; apply Tree.letIn <;> first | assumption | apply_assumption
  · intros; rw [Nat.add_right_comm]; apply Tree.call <;> first | assumption | apply_assumption
  · intros; rw [Nat.add_right_comm]; apply Tree.tup <;> first | assumption | apply_assumption
  · intros; rw [Nat.add_right_comm]; apply Tree.cas <;> first | assumption | apply_assumption
  · intros; rw [Nat.add_right_comm]; apply Tree.len <;> first | assumption | apply_assumption
  · intros; rw [Nat.add_right_comm]; apply Tree.get <;> first | assumption | apply_assumption
  · intros; rw [Nat.add_right_comm]; apply Tree.prim <;> first | assumption | apply_assumption
  · intros; rw [Nat.add_right_comm]; apply Tree.primTwice <;> first | assumption | apply_assumption
  · intros; exact .nil
  · intros; apply Forest.cons <;> apply_assumption

theorem certificate_within_budget {cx d f scope st j e sf}(h:Tree cx d f scope st j e sf)
    (enough:f≤d.sites.length+2) :
    (Decode.expr cx d scope j).run st=.ok (e,sf) := by
  have hh:f+(d.sites.length+2-f)=d.sites.length+2:=by omega
  have hp:=h.pad (d.sites.length+2-f)
  rw [hh] at hp
  exact hp.sound

theorem certificate_fuel_stable {cx d f scope st j e sf}(h:Tree cx d f scope st j e sf)
    (m:Nat)(enough:f≤m) :
    (Decode.exprFuel m cx d scope j).run st=.ok (e,sf) := by
  have hh:f+(m-f)=m:=by omega
  have hp:=h.pad (m-f)
  rw [hh] at hp
  exact hp.sound
#print axioms Tree.pad
#print axioms certificate_within_budget
#print axioms certificate_fuel_stable
end LoomE4.Document652
