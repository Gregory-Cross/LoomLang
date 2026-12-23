import LargeCycleDefs
import PointDefs
namespace Construct

theorem cycleAt_mem (m id j : Nat) (hm : 3≤m) (hj : j<m) :
    cycleAt m id j ∈ partPoints m id := by
  rw [partPoints_map]
  have hm1 : m≠1 := by omega
  have hm2 : m≠2 := by omega
  by_cases h0 : j=0
  · subst j
    refine List.mem_map.mpr ⟨0,List.mem_range.mpr hj,?_⟩
    simp only [pointAt,cycleAt,beq_iff_eq,if_neg hm1,if_neg hm2,if_pos rfl,if_true]
  by_cases h1 : j=1
  · subst j
    refine List.mem_map.mpr ⟨1,List.mem_range.mpr hj,?_⟩
    simp only [pointAt,cycleAt,beq_iff_eq,if_neg hm1,if_neg hm2,if_neg h0,if_pos rfl,if_true]
  · let i := m-j+1
    have hi : i<m := by omega
    have hi0 : i≠0 := by omega
    have hi1 : i≠1 := by omega
    refine List.mem_map.mpr ⟨i,List.mem_range.mpr hi,?_⟩
    simp only [pointAt,cycleAt,beq_iff_eq,if_neg hm1,if_neg hm2,if_neg hi0,if_neg hi1,if_neg h0,if_neg h1]
    congr 1 <;> omega

theorem partPoints_large_covered (m id : Nat) (hm : 3≤m) (p : Point) (h : p∈partPoints m id) :
    ∃ j<m, cycleAt m id j=p := by
  rw [partPoints_map] at h
  obtain ⟨i,hi,rfl⟩ := List.mem_map.mp h
  have hi' := List.mem_range.mp hi
  have hm1 : m≠1 := by omega
  have hm2 : m≠2 := by omega
  by_cases h0 : i=0
  · subst i
    refine ⟨0,hi',?_⟩
    simp only [pointAt,cycleAt,beq_iff_eq,if_neg hm1,if_neg hm2,if_pos rfl,if_true]
  by_cases h1 : i=1
  · subst i
    refine ⟨1,hi',?_⟩
    simp only [pointAt,cycleAt,beq_iff_eq,if_neg hm1,if_neg hm2,if_neg h0,if_pos rfl,if_true]
  · let j := m-(i-1)
    have hj : j<m := by omega
    have hj0 : j≠0 := by omega
    have hj1 : j≠1 := by omega
    refine ⟨j,hj,?_⟩
    simp only [pointAt,cycleAt,beq_iff_eq,if_neg hm1,if_neg hm2,if_neg h0,if_neg h1,if_neg hj0,if_neg hj1]
    congr 1 <;> omega
#print axioms cycleAt_mem
#print axioms partPoints_large_covered
end Construct
