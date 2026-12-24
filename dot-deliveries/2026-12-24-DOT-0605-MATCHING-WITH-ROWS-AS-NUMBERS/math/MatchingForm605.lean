import MatchingScan605
namespace MatchingPacked605
open Matching15

def packedCheck (l r : Nat) (G M : List Nat) (A B : Nat) : Bool :=
  decide (G.length=l) && decide (M.length=l) &&
  decide (A>>>l=0) && decide (B>>>r=0) &&
  scan r G M A B l 0

theorem packedCheck_iff (l r : Nat) (G M : List Nat) (A B : Nat) :
    packedCheck l r G M A B=true ↔ TightGood l r G M A B := by
  simp only [packedCheck,Bool.and_eq_true,decide_eq_true_eq,shift_zero_iff]
  constructor
  · rintro ⟨⟨⟨⟨hG,hM⟩,hA⟩,hB⟩,hscan⟩
    exact (scan_tight_iff l r G M A B hG hM hA hB).mp hscan
  · intro h
    obtain ⟨hG,hM,_,_,hA,hB⟩ := h.1
    exact ⟨⟨⟨⟨hG,hM⟩,hA⟩,hB⟩,(scan_tight_iff l r G M A B hG hM hA hB).mpr h⟩

theorem packedCheck_maximum (l r : Nat) (G M : List Nat) (A B : Nat)
    (h : packedCheck l r G M A B=true) :
    Maximum (rowGraph l r G) (matchGraph l r M) := by
  have ht := (packedCheck_iff l r G M A B).mp h
  exact Matching15.optimal ht.2.1 ht.2.2.1 ht.2.2.2

theorem rowGraph_good (l r : Nat) (G : List Nat) : GraphGood l r (rowGraph l r G) := by
  constructor
  · unfold rowGraph
    rw [List.nodup_iff_pairwise_ne,List.pairwise_flatMap]
    constructor
    · intro i _
      rw [List.pairwise_map]
      have h := maskList_nodup r (rowAt G i)
      rw [List.nodup_iff_pairwise_ne] at h
      exact h.imp (fun hn he => hn (congrArg Prod.snd he))
    · have h : (List.range l).Pairwise (· ≠ ·) := List.nodup_range
      apply h.imp
      intro a b hab x hx y hy he
      obtain ⟨u,_,rfl⟩ := List.mem_map.mp hx
      obtain ⟨v,_,rfl⟩ := List.mem_map.mp hy
      exact hab (congrArg Prod.fst he)
  · rintro ⟨i,j⟩ hm
    obtain ⟨hi,hj,_⟩ := (mem_rowGraph _ _ _ _ _).mp hm
    exact ⟨hi,hj⟩

theorem maskCover_good (l r A B : Nat) : CoverGood l r (maskList l A) (maskList r B) :=
  ⟨maskList_nodup l A, maskList_nodup r B,
    fun i hi=>((mem_maskList _ _ _).mp hi).1,
    fun j hj=>((mem_maskList _ _ _).mp hj).1⟩

end MatchingPacked605
#print axioms MatchingPacked605.packedCheck_iff
#print axioms MatchingPacked605.packedCheck_maximum
