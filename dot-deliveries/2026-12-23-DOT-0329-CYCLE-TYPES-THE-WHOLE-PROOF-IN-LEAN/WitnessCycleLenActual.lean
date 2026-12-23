import WitnessCycleLen
namespace Construct

theorem witness_cycleLen_actual_part (parts:List Nat) (i m:Nat) (hi:parts[i]?=some m)
    (p:Point) (hp:p∈partPoints m i) : cycleLen (witness parts) (reflect parts.sum (pointRank parts p))=m := by
  have hper := witness_exact_part_period parts i m hi p hp
  have hpos : 0<m := by cases m with | zero => contradiction | succ m => exact Nat.succ_pos _
  have hmem : m∈parts := List.mem_of_getElem? hi
  have hl : m≤(witness parts).length := by rw [(witness_permutation parts).1]; exact part_le_sum parts m hmem
  exact cycleLen_first_return _ _ _ hpos hl hper.1 hper.2

theorem witness_every_label_period (parts:List Nat) (j:Nat) (hj:InRange parts.sum j) :
    ∃ (i m:Nat), parts[i]?=some m ∧ cycleLen (witness parts) j=m := by
  let r:=reflect parts.sum j
  have hr:InRange parts.sum r := reflect_closed _ _ hj
  have hb:r-1<(points parts).length := by rw [points_length]; unfold InRange at hr; omega
  let p:Point := (points parts)[r-1]
  have hp:p∈points parts := List.getElem_mem hb
  obtain ⟨i,m,hi,hm⟩ := point_origin parts p hp
  refine ⟨i,m,hi,?_⟩
  have hval := witness_cycleLen_actual_part parts i m hi p hm
  have hlabel : pointRank parts p=r := by
    unfold pointRank p
    rw [rank_at_index parts (r-1) hb]
    unfold InRange at hr; omega
  rw [hlabel] at hval
  change cycleLen (witness parts) (reflect parts.sum (reflect parts.sum j))=m at hval
  rwa [reflect_twice parts.sum j hj] at hval
#print axioms witness_cycleLen_actual_part
#print axioms witness_every_label_period
end Construct
