import CodeProved
namespace LoomE4.ShelfCode88
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
def sample13 (d:Nat) : Value := question 3 [[1,1,1]] d (rows [[1],[1,1,1]]) (rows [[0,0,0],[1,1,1]])
theorem sample_yes : Returns program (sample13 3) yes ⟨4067,250⟩ :=
  returns_of_computed (n:=6000) (k:=⟨10000,1000⟩) (by exact rfl)
theorem sample_no : Returns program (sample13 4) (.case truth 0 .empty) ⟨2269,140⟩ :=
  returns_of_computed (n:=4000) (k:=⟨10000,1000⟩) (by exact rfl)
theorem sample_distance : LoomE3.ShelfCode.Least 3 [[1,1,1]] 3 := by
  obtain ⟨o,ho,_,hg,_⟩:=sample_yes ⟨4067,250⟩
  obtain ⟨n,G,d,w,l,he,_,hl⟩:=distanceRun none _ _ o ho (hg ⟨Nat.le_refl _,Nat.le_refl _⟩).1
  simp only [sample13,question,Value.tuple.injEq,List.cons.injEq,Value.nat.injEq] at he
  obtain ⟨rfl,hG,rfl,_⟩:=he
  rwa [← rows_inj hG] at hl
#print axioms sample_yes
#print axioms sample_no
#print axioms sample_distance
end LoomE4.ShelfCode88
