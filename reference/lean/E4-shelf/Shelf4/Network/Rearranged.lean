import Shelf4.Network.Zeros
import Init.Data.List.Nat.Perm
/-
A valid network only rearranges its input, and neighbours in order means all in order.
-/
namespace LoomE4.Network

theorem read_eq_get (xs : List Nat) (i : Nat) (hi : i < xs.length) : read xs i = xs[i] :=
  (List.getElem_eq_getD 0).symm

theorem step_perm (c : Cmp) (xs : List Nat) (h : c.1 < c.2 ∧ c.2 < xs.length) :
    List.Perm (step c xs) xs := by
  have hi : c.1 < xs.length := Nat.lt_trans h.1 h.2
  unfold step
  rw [read_eq_get xs c.1 hi, read_eq_get xs c.2 h.2]
  by_cases hle : xs[c.1] ≤ xs[c.2]
  · simp [Nat.min_eq_left hle, Nat.max_eq_right hle]
  · have hle' : xs[c.2] ≤ xs[c.1] := by omega
    rw [Nat.min_eq_right hle', Nat.max_eq_left hle']
    exact List.set_set_perm hi h.2

theorem run_perm (n : Nat) (cs : List Cmp) (xs : List Nat) (hx : xs.length = n) (hv : valid n cs) :
    List.Perm (run cs xs) xs := by
  induction cs generalizing xs with
  | nil => exact List.Perm.refl _
  | cons c cs ih =>
    have hc := hv c (List.mem_cons_self ..)
    have hs : c.1 < c.2 ∧ c.2 < xs.length := by simpa [hx] using hc
    have htail : valid n cs := fun d hd => hv d (List.mem_cons_of_mem _ hd)
    exact (ih (step c xs) (by simpa using hx) htail).trans (step_perm c xs hs)

theorem sorted_between (xs : List Nat) (hs : SortedN xs) (i d : Nat)
    (h : i+d < xs.length) : read xs i ≤ read xs (i+d) := by
  induction d with
  | zero => simp
  | succ d ih =>
    have h' : i+d < xs.length := by omega
    exact Nat.le_trans (ih h') (hs (i+d) h)

theorem sorted_pairwise (xs : List Nat) : SortedN xs ↔ List.Pairwise (fun a b => a ≤ b) xs := by
  rw [List.pairwise_iff_getElem]
  constructor
  · intro h i j hi hj hij
    have h' : i+(j-i) = j := by omega
    have hh := sorted_between xs h i (j-i) (by simpa [h'] using hj)
    rw [h', read_eq_get xs i hi, read_eq_get xs j hj] at hh
    exact hh
  · intro h i hi
    have hi' : i < xs.length := by omega
    rw [read_eq_get xs i hi', read_eq_get xs (i+1) hi]
    exact h i (i+1) hi' hi (by omega)

/-- For a valid network the mask is 0 exactly if every list comes out rearranged and in order. -/
theorem badAll_zero_iff_sorting (n : Nat) (cs : List Cmp) (columns : List Nat)
    (hv : valid n cs) (hinit : initial n columns) (hb : bounded (2^n) columns) :
    badAll (2^n) (runPacked cs columns) = 0 ↔
      ∀ xs : List Nat, xs.length = n → List.Perm (run cs xs) xs ∧ List.Pairwise (fun a b => a ≤ b) (run cs xs) := by
  rw [badAll_zero_iff_sorts n cs columns hinit hb]
  constructor
  · intro hs xs hx
    exact ⟨run_perm n cs xs hx hv, (sorted_pairwise _).1 (hs xs hx)⟩
  · intro hs xs hx
    exact (sorted_pairwise _).2 (hs xs hx).2

end LoomE4.Network
