import RamseyMath
namespace Ramsey628
open Ramsey612
set_option linter.unusedSimpArgs false
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000

def enumerate (rs : List Nat) (n k i C mode : Nat) : List (List Nat) :=
  if k=0 then [[]]
  else if n≤i ∨ n-i<k ∨ C>>>i=0 then []
  else if C.testBit i then
    (enumerate rs n (k-1) (i+1) (C&&&neighbors n (read rs i) mode) mode).map (i::·) ++
    enumerate rs n k (i+1) C mode
  else enumerate rs n k (i+1) C mode
termination_by n-i
decreasing_by all_goals omega

theorem enumerate_correct (rs : List Nat) (n k i C mode : Nat) (xs : List Nat) :
  xs ∈ enumerate rs n k i C mode ↔ ChoiceSet n rs mode k i C xs := by
  rw [enumerate]
  by_cases hk:k=0
  · subst k
    simp only [ite_true,List.mem_singleton]
    constructor
    · rintro rfl; simp [ChoiceSet]
    · intro h
      exact List.length_eq_zero_iff.mp h.1
  · simp only [hk,ite_false]
    by_cases hp:n≤i ∨ n-i<k ∨ C>>>i=0
    · simp only [hp,ite_true,List.not_mem_nil,false_iff]
      intro h
      rcases hp with h0|h1|h2
      · have :=choice_bound h;omega
      · have :=choice_bound h;omega
      · exact no_choices_zero hk h2 ⟨xs,h⟩
    · simp only [hp,ite_false]
      have hi:i<n:=by omega
      by_cases hc:C.testBit i=true
      · simp only [hc,ite_true,List.mem_append,List.mem_map]
        constructor
        · rintro (⟨ys,hy,rfl⟩|hs)
          · exact choice_include rs n mode k i C hi (by omega) hc ys ((enumerate_correct rs n (k-1) (i+1) (C&&&neighbors n (read rs i) mode) mode ys).mp hy)
          · exact choice_skip rs n mode k i C xs ((enumerate_correct rs n k (i+1) C mode xs).mp hs)
        · intro h
          rcases choice_split rs n mode k i C (by omega) xs h with ⟨ys,rfl,_,hy⟩|hs
          · exact Or.inl ⟨ys,(enumerate_correct rs n (k-1) (i+1) (C&&&neighbors n (read rs i) mode) mode ys).mpr hy,rfl⟩
          · exact Or.inr ((enumerate_correct rs n k (i+1) C mode xs).mpr hs)
      · simp only [hc,Bool.false_eq_true,ite_false]
        rw [enumerate_correct rs n k (i+1) C mode xs]
        constructor
        · exact choice_skip rs n mode k i C xs
        · intro h
          rcases choice_split rs n mode k i C (by omega) xs h with ⟨ys,_,hb,_⟩|hs
          · exact False.elim (hc hb)
          · exact hs
termination_by n-i
decreasing_by all_goals omega

def anchored (rs : List Nat)(n k mode : Nat) : List (List Nat) :=
  (enumerate rs n (k-1) 1 ((2^n-1)&&&neighbors n (read rs 0) mode) mode).map (0::·)

theorem anchored_correct (rs : List Nat)(n k mode : Nat)(hn:0<n)(hk:0<k)(xs:List Nat):
  xs ∈ anchored rs n k mode ↔ Spoil n rs mode k xs ∧ xs.head? = some 0 := by
  unfold anchored
  simp only [List.mem_map]
  constructor
  · rintro ⟨ys,hm,rfl⟩
    have hy:ChoiceSet n rs mode (k-1) 1 ((2^n-1)&&&neighbors n (read rs 0) mode) ys:=
      (enumerate_correct rs n (k-1) 1 ((2^n-1)&&&neighbors n (read rs 0) mode) mode ys).mp hm
    have h:ChoiceSet n rs mode k 0 (2^n-1) (0::ys):=
      choice_include rs n mode k 0 (2^n-1) hn hk (all_mask_bit n 0 hn) ys hy
    exact ⟨(spoiled_iff_choice rs n mode k (0::ys)).mp h,rfl⟩
  · rintro ⟨hs,hh⟩
    have h:ChoiceSet n rs mode k 0 (2^n-1) xs := (spoiled_iff_choice rs n mode k xs).mpr hs
    rcases choice_split rs n mode k 0 (2^n-1) hk xs h with ⟨ys,rfl,_,hy⟩|hskip
    · exact ⟨ys,(enumerate_correct rs n (k-1) 1 ((2^n-1)&&&neighbors n (read rs 0) mode) mode ys).mpr hy,rfl⟩
    · rcases xs with _|⟨x,ys⟩
      · simp at hh
      · simp at hh
        subst x
        have z:1≤0 := (hskip.2.1 0 (by simp)).1
        omega

#print axioms enumerate_correct
#print axioms anchored_correct
end Ramsey628
