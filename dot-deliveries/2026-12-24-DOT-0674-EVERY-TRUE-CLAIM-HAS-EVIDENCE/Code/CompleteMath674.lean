import Shelf.Code.Proved
namespace LoomE3.ShelfCode
set_option maxRecDepth 100000
set_option maxHeartbeats 5000000

def coef674 (m : Nat) (S : Nat → Bool) : List Nat :=
  (List.range m).map fun i => if S i then 1 else 0

def plus674 (n : Nat) (x y : List Nat) : List Nat :=
  (List.range n).map fun i => (at_ x i + at_ y i)%2

def lower674 (n : Nat) (G : List (List Nat)) : Nat → List (List Nat)
  | 0 => [(List.range n).map fun _ => 0]
  | j+1 => let old := lower674 n G j
           old ++ old.map (fun x => plus674 n x (G[j]?.getD []))

theorem lower674_length (n : Nat) (G : List (List Nat)) (j : Nat) :
    (lower674 n G j).length = 2^j := by
  induction j with
  | zero => rfl
  | succ j ih => simp [lower674,ih,Nat.pow_succ,Nat.mul_two]

theorem plus674_binary (n : Nat) (x y : List Nat) : Binary n (plus674 n x y) := by
  apply binary_of (by simp [plus674])
  intro i hi
  simp [plus674,at_,hi,Nat.mod_lt _ (by decide : 0<2)]

theorem lower674_binary (n : Nat) (G : List (List Nat)) (j : Nat) :
    ∀ x ∈ lower674 n G j, Binary n x := by
  induction j with
  | zero =>
    intro x hx
    simp [lower674] at hx
    subst x
    apply binary_of (by simp)
    intro i hi
    simp [at_,hi]
  | succ j ih =>
    intro x hx
    simp only [lower674,List.mem_append,List.mem_map] at hx
    rcases hx with hx | ⟨y,hy,rfl⟩
    · exact ih x hx
    · exact plus674_binary n y _

theorem lower674_member (n : Nat) (G : List (List Nat)) (j : Nat) :
    ∀ x ∈ lower674 n G j, ∃ S : Nat → Bool, ∀ i, i<n → at_ x i = part G S i j := by
  induction j with
  | zero =>
    intro x hx
    simp [lower674] at hx
    subst x
    exact ⟨fun _ => false,fun i hi => by simp [at_,hi,part,sumTo_zero]⟩
  | succ j ih =>
    intro x hx
    simp only [lower674,List.mem_append,List.mem_map] at hx
    rcases hx with hx | ⟨y,hy,rfl⟩
    · obtain ⟨S,hS⟩ := ih x hx
      let T := fun r => if r=j then false else S r
      have hp : ∀ i, part G T i j = part G S i j := by
        intro i
        unfold part; congr 1
        apply sumTo_congr
        intro r hr
        simp [T,show r≠j by omega]
      exact ⟨T,fun i hi => by rw [hS i hi,part_succ,hp]; simp [T,Nat.mod_eq_of_lt part_lt]⟩
    · obtain ⟨S,hS⟩ := ih y hy
      let T := fun r => if r=j then true else S r
      have hp : ∀ i, part G T i j = part G S i j := by
        intro i
        unfold part; congr 1
        apply sumTo_congr
        intro r hr
        simp [T,show r≠j by omega]
      exact ⟨T,fun i hi => by rw [part_succ,hp]; simp [plus674,at_,hi,T,← hS i hi]⟩

theorem least674_weights {n G d} (h : Least n G d) :
    0<d ∧ (∃ S, ones n G S=d) ∧ ∀ S, ones n G S=0 ∨ d≤ones n G S := by
  refine ⟨(least_pos h).1,?_,?_⟩
  · obtain ⟨S,T,_,hST⟩ := h.1
    exact ⟨fun r => S r != T r, distance_ones ▸ hST⟩
  · intro S
    by_cases he : ones n G S=0
    · exact Or.inl he
    · right
      have hne : word n G S ≠ word n G (fun _ => false) := by
        intro hh
        have hz := same_word.mpr hh
        simp only [Bool.bne_false] at hz
        exact he hz
      have hh := h.2 S (fun _ => false) hne
      rw [distance_ones] at hh
      simpa only [Bool.bne_false] using hh

theorem lower674_weights {n G d} (h : Least n G d) :
    ∀ x ∈ lower674 n G G.length, sumTo (at_ x) n=0 ∨ d≤sumTo (at_ x) n := by
  intro x hx
  obtain ⟨S,hs⟩ := lower674_member n G G.length x hx
  rw [sumTo_congr hs]
  exact (least674_weights h).2.2 S

theorem coef674_binary (m : Nat) (S : Nat→Bool) : Binary m (coef674 m S) := by
  apply binary_of (by simp [coef674])
  intro i hi
  cases hs:S i <;> simp [coef674,at_,hi,hs]

theorem word674_binary (n : Nat) (G : List (List Nat)) (S : Nat→Bool) :
    Binary n (word n G S) := by
  apply binary_of (by simp [word])
  intro i hi
  rw [at_word hi]; exact part_lt

theorem coef674_select (m : Nat) (S : Nat→Bool) (i : Nat) (hi : i<m) :
    (at_ (coef674 m S) i=1) = (S i=true) := by
  cases hs:S i <;> simp [coef674,at_,hi,hs]

theorem witness674 {n G d} (h : Least n G d) :
    ∃ c w, Binary G.length c ∧ Binary n w ∧
      (∀ i, i<n → at_ w i=part G (fun j => at_ c j=1) i G.length) ∧
      sumTo (at_ w) n=d := by
  obtain ⟨S,hS⟩ := (least674_weights h).2.1
  refine ⟨coef674 G.length S,word n G S,coef674_binary _ _,word674_binary _ _ _,?_,?_⟩
  · intro i hi
    rw [at_word hi]
    unfold part; congr 1
    apply sumTo_congr
    intro j hj
    cases hs:S j <;> simp [coef674,at_,hj,hs]
  · rw [sumTo_congr (fun i hi => at_word hi)]
    exact hS

theorem lower674_prefix (n : Nat) (G : List (List Nat)) (j m k : Nat)
    (hj : j≤m) (hk : k<2^j) :
    (lower674 n G m)[k]? = (lower674 n G j)[k]? := by
  induction m with
  | zero =>
    have he : j=0 := by omega
    subst j
    rfl
  | succ m ih =>
    by_cases he : j=m+1
    · subst j; rfl
    · have hj' : j≤m := by omega
      have hp : 2^j≤2^m := Nat.pow_le_pow_right (by decide) hj'
      rw [lower674, List.getElem?_append_left (by rw [lower674_length]; omega)]
      exact ih hj'

theorem lower674_pair (n : Nat) (G : List (List Nat)) (j m k : Nat)
    (hj : j<m) (hk : k<2^j) :
    (lower674 n G m)[2^j+k]? =
      ((lower674 n G m)[k]?).map (fun x=>plus674 n x (G[j]?.getD [])) := by
  rw [lower674_prefix n G (j+1) m (2^j+k) (by omega) (by rw [Nat.pow_succ,Nat.mul_two]; omega)]
  rw [lower674_prefix n G j m k (by omega) hk]
  simp [lower674,List.getElem?_append_right,lower674_length,show 2^j≤2^j+k by omega]

theorem lower674_zero (n : Nat) (G : List (List Nat)) (m : Nat) :
    (lower674 n G m)[0]? = some ((List.range n).map fun _=>0) := by
  rw [lower674_prefix n G 0 m 0 (by omega) (by decide)]
  rfl

#print axioms witness674
#print axioms lower674_weights
end LoomE3.ShelfCode
