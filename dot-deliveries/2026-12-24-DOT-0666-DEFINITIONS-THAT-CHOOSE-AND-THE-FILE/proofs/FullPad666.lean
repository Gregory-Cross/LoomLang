import FullComplete666
namespace LoomE4.Document652
open LoomE4.Decode
set_option maxHeartbeats 5000000

theorem FullTree666.pad {cx d f scope st j e sf}(h:FullTree666 cx d f scope st j e sf)(k:Nat):
    FullTree666 cx d (f+k) scope st j e sf := by
  refine FullTree666.rec
    (motive_1:=fun f scope st j e sf _=>∀ k,FullTree666 cx d (f+k) scope st j e sf)
    (motive_2:=fun f scope st js es sf _=>∀ k,FullForest666 cx d (f+k) scope st js es sf)
    (motive_3:=fun f scope own st js es sf _=>∀ k,FullArms666 cx d (f+k) scope own st js es sf)
    ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ h k
  · intros; rw [Nat.add_right_comm]; apply FullTree666.loc <;> assumption
  · intros; rw [Nat.add_right_comm]; apply FullTree666.lit <;> assumption
  · intros; rw [Nat.add_right_comm]; apply FullTree666.letIn <;> first | assumption | apply_assumption
  · intros; rw [Nat.add_right_comm]; apply FullTree666.call <;> first | assumption | apply_assumption
  · intros; rw [Nat.add_right_comm]; apply FullTree666.tup <;> first | assumption | apply_assumption
  · intros; rw [Nat.add_right_comm]; apply FullTree666.cas <;> first | assumption | apply_assumption
  · intros; rw [Nat.add_right_comm]; apply FullTree666.len <;> first | assumption | apply_assumption
  · intros; rw [Nat.add_right_comm]; apply FullTree666.get <;> first | assumption | apply_assumption
  · intros; rw [Nat.add_right_comm]; apply FullTree666.prim <;> first | assumption | apply_assumption
  · intros; rw [Nat.add_right_comm]; apply FullTree666.primTwice <;> first | assumption | apply_assumption
  · intros; rw [Nat.add_right_comm]; apply FullTree666.analysisNone <;> first | assumption | apply_assumption
  · intros; rw [Nat.add_right_comm]; apply FullTree666.analysisSome <;> first | assumption | apply_assumption
  · intros; exact .nil
  · intros; apply FullForest666.cons <;> apply_assumption
  · intros; exact .nil
  · intros; apply FullArms666.cons <;> apply_assumption

theorem full_expr_success_larger666 {cx d f scope st j e sf}
    (h:(exprFuel f cx d scope j).run st=.ok (e,sf))(m:Nat)(hm:f≤m):
    (exprFuel m cx d scope j).run st=.ok (e,sf):=by
  have hc:=FullTree666.complete666 cx d f scope st sf j e h
  have hp:=hc.pad (m-f)
  have he:f+(m-f)=m:=by omega
  rw [he] at hp
  exact hp.sound
#print axioms FullTree666.pad
#print axioms full_expr_success_larger666
end LoomE4.Document652
