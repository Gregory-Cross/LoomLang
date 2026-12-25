import Shelf4.Network.Sound
/-
The other direction: every valid network gets an answer, and nothing else does.
-/
namespace LoomE4.Network

theorem valid_from_true (n : Nat) (cs : List Cmp) (k : Nat) (hk : k ≤ cs.length) (hv : valid n cs) :
 program.value 10 [.nat n, netVal cs, .nat cs.length, .nat k] = some (.nat 1) := by
 body_raw val_valid body_valid
 by_cases he : k = cs.length
 · simp [ebit, he]
 · have hkl : k < cs.length := by omega
   simp only [ebit_nat, he, ite_false, Nat.reduceEqDiff, get_net cs k hkl]
   obtain ⟨hi, hj⟩ := hv cs[k] (List.getElem_mem _)
   change (if ebit (.nat 2) (.nat 2) = 1 then
     if lbit (.nat cs[k].1) (.nat cs[k].2) = 1 then
       if lbit (.nat cs[k].2) (.nat n) = 1 then
          program.value 10 [.nat n, netVal cs, .nat cs.length, .nat (k+1)]
       else some (.nat 0) else some (.nat 0) else some (.nat 0)) = some (.nat 1)
   simp only [ebit_nat, lbit_nat, ite_true, hi, hj]
   exact valid_from_true n cs (k+1) (by omega) hv
termination_by cs.length-k
decreasing_by omega

theorem check_valid_eq (n : Nat) (cs : List Cmp) (hv : valid n cs) :
 program.value 16 [question n cs] = program.value 15 [.nat n, netVal cs, .nat cs.length] := by
 body_raw val_check body_check
 have hl : (lengthEvent (netVal cs)).2 = .nat cs.length := by simp [netVal, lengthEvent]
 have hg0 : (getEvent (question n cs) (.nat 0)).2 = .nat n := rfl
 have hg1 : (getEvent (question n cs) (.nat 1)).2 = netVal cs := rfl
 have hq : (lengthEvent (question n cs)).2 = .nat 2 := rfl
 simp only [hq, hg0, hg1, hl]
 change (if ebit (.nat 2) (.nat 2) = 1 then
   if ebit (.nat n) (.nat n) = 1 then
     if ebit (.nat cs.length) (.nat cs.length) = 1 then
       (program.value 10 [.nat n, netVal cs, .nat cs.length, .nat 0]).bind fun w => onOrder (primEvent .compare w (.nat 1)).2
        (fun _ => program.value 15 [.nat n, netVal cs, .nat cs.length]) (some invalid)
     else some invalid else some invalid else some invalid) = _
 simp only [ebit_nat, ite_true, valid_from_true n cs 0 (Nat.zero_le _) hv, Option.bind_some, guard_nat]

/-- Every valid network has a price from which on an uninterrupted run returns the right one of the two answers. No formula for the price. -/
theorem typed_returns (n : Nat) (cs : List Cmp) (hv : valid n cs) :
 ∃ o p, Returns program (question n cs) o p ∧
 ((o = yes ∧ (∀ xs : List Nat, xs.length = n → List.Perm (run cs xs) xs ∧ List.Pairwise (fun a b => a ≤ b) (run cs xs))) ∨
  (∃ j, o = no j ∧ j < 2^n ∧ (inputBits n j).length = n ∧ binary (inputBits n j) ∧ ¬ SortedN (run cs (inputBits n j)))) := by
 obtain ⟨o, ho, hs⟩ := result_sound n cs hv
 have hvalue : program.value program.entry [question n cs] = some o := by
   change program.value 16 [question n cs] = some o
   rw [check_valid_eq n cs hv, ho]
 obtain ⟨p, hp⟩ := returns_of_value hvalue
 exact ⟨o, p, hp, hs⟩

/-- Any other input gets neither yes nor no. -/
theorem malformed_no_claim (σ : Schedule) (v : Value) (k : Pair) (out : Outcome)
 (hr : Runs program σ v k out) (hbad : ∀ n cs, v = question n cs → ¬valid n cs) :
 ¬∃ o, out.result = .returned o ∧ (o = yes ∨ ∃ j, o = no j) := by
 rintro ⟨o, ho, ht⟩
 obtain ⟨n, cs, hv, hvalid, _⟩ := check_run_sound σ v k out hr o ho ht
 exact hbad n cs hv hvalid

end LoomE4.Network
