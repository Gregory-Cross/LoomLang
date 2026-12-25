import CompleteMath674
namespace LoomE3.ShelfCode

theorem lower674_covers (n : Nat) (G : List (List Nat)) (j : Nat) (S : Nat→Bool) :
    ∃ x ∈ lower674 n G j, ∀ i,i<n → at_ x i=part G S i j := by
  induction j with
  | zero =>
    refine ⟨(List.range n).map (fun _=>0),by simp [lower674],?_⟩
    intro i hi
    simp [at_,hi,part,sumTo_zero]
  | succ j ih =>
    obtain ⟨x,hx,hs⟩:=ih
    by_cases hS:S j
    · refine ⟨plus674 n x (G[j]?.getD []),?_,?_⟩
      · simp only [lower674,List.mem_append,List.mem_map]
        exact Or.inr ⟨x,hx,rfl⟩
      · intro i hi
        rw [part_succ]
        simp [plus674,at_,hi,hS,← hs i hi]
    · refine ⟨x,?_,?_⟩
      · simp only [lower674,List.mem_append]
        exact Or.inl hx
      · intro i hi
        rw [hs i hi,part_succ]
        simp [hS,Nat.mod_eq_of_lt part_lt]

theorem lower674_full_word (n : Nat) (G : List (List Nat)) (S : Nat→Bool) :
    word n G S ∈ lower674 n G G.length := by
  obtain ⟨x,hx,hs⟩:=lower674_covers n G G.length S
  have hb := lower674_binary n G G.length x hx
  have he : x=word n G S := by
    apply List.ext_getElem
    · simp [hb.1,word]
    · intro i h1 h2
      have hi:i<n:=by simpa [hb.1] using h1
      have h := hs i hi
      rw [← at_word hi] at h
      simpa [at_,List.getElem?_eq_getElem h1,List.getElem?_eq_getElem h2] using h
  simpa [he] using hx

#print axioms lower674_covers
#print axioms lower674_full_word
end LoomE3.ShelfCode
