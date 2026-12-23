import Construct
namespace Construct

theorem range_find_first (f:Nat→Bool) (n s m:Nat) (hs:s≤m) (hm:m<s+n)
    (hit:f m=true) (earlier:∀ k, s≤k → k<m → f k=false) :
    (List.range' s n).find? f = some m := by
  induction n generalizing s with
  | zero => omega
  | succ n ih =>
    rw [List.range'_succ]
    by_cases e:s=m
    · subst s
      exact List.find?_cons_of_pos hit
    · have hlt : s<m := by omega
      have hf := earlier s (Nat.le_refl _) hlt
      rw [List.find?_cons_of_neg (by rw [hf]; decide)]
      exact ih (s+1) (by omega) (by omega) (fun k hk hk' => earlier k (by omega) hk')

theorem cycleLen_first_return (p:List Nat) (i m:Nat) (hm:0<m) (hlen:m≤p.length)
    (hit:iter p m i=i) (early:∀ k, 0<k → k<m → iter p k i≠i) : cycleLen p i=m := by
  unfold cycleLen
  rw [List.range_eq_range',← List.range'_succ_left]
  have hfind : (List.range' 1 p.length).find? (fun k => iter p k i == i)=some m := by
    apply range_find_first _ _ _ _ (by omega) (by omega)
    · rw [hit]
      exact beq_self_eq_true _
    · intro k hk hkm
      exact beq_eq_false_iff_ne.mpr (early k (by omega) hkm)
  change ((List.range' 1 p.length).find? (fun k => iter p k i == i)).getD 0=m
  rw [hfind]
  rfl
#print axioms range_find_first
#print axioms cycleLen_first_return
end Construct
