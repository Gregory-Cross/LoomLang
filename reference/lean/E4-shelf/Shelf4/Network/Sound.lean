import Shelf4.Network.Run
import Shelf4.Network.Rearranged
/-
The first theorem on runs: whoever gets a yes or a no can trust it.
-/
namespace LoomE4.Network

theorem guard_accept (x a b : Option Value) (o : Value) (hn : Value.none ≠ o) (hb : b ≠ some o)
 (h : (x.bind fun v => onOrder (primEvent .compare v (.nat 1)).2 (fun _ => a) b) = some o) :
 x = some (.nat 1) ∧ a = some o := by
 cases x with
 | none => contradiction
 | some v =>
   cases v with
   | nat m =>
     simp only [Option.bind_some, guard_nat] at h
     split at h
     · rename_i hm; subst m; exact ⟨rfl, h⟩
     · exact False.elim (hb h)
   | tuple vs => simp [primEvent, onOrder, Value.none, option] at h; exact False.elim (hn (by simpa [Value.none, option] using h))
   | case c j v => simp [primEvent, onOrder, Value.none, option] at h; exact False.elim (hn (by simpa [Value.none, option] using h))

/-- If the program returned anything but `none` and `invalid`, the input was a question on a valid network. -/
theorem check_extract (v o : Value) (hn : Value.none ≠ o) (hi : invalid ≠ o)
 (h : program.value 16 [v] = some o) :
 ∃ n cs, v = question n cs ∧ valid n cs ∧ program.value 15 [.nat n, netVal cs, .nat cs.length] = some o := by
  revert h
  body_raw val_check body_check
  intro h
  by_cases hl : ebit (lengthEvent v).2 (.nat 2) = 1
  · rw [ite_eq_left hl] at h
    obtain ⟨m, p, h1, h2, h3⟩ := (ebit_one _ _).1 hl
    simp only [Value.nat.injEq] at h2
    subst p m
    obtain ⟨vs, hv, hlen⟩ := length_nat.1 h1
    subst v
    obtain ⟨a, b', hvs⟩ : ∃ a b, vs = [a, b] := by
      rcases vs with _|⟨a, _|⟨b, _|⟨c, rest⟩⟩⟩ <;> simp at hlen ⊢
    subst vs
    change (if ebit a a = 1 then
      if ebit (lengthEvent b').2 (lengthEvent b').2 = 1 then
        (program.value 10 [a, b', (lengthEvent b').2, .nat 0]).bind fun w => onOrder (primEvent .compare w (.nat 1)).2
          (fun _ => program.value 15 [a, b', (lengthEvent b').2]) (some invalid)
      else some invalid else some invalid) = some o at h
    by_cases hnat : ebit a a = 1
    · rw [ite_eq_left hnat] at h
      obtain ⟨n, rfl⟩ := (ebit_self_one a).1 hnat
      by_cases hs : ebit (lengthEvent b').2 (lengthEvent b').2 = 1
      · rw [ite_eq_left hs] at h
        obtain ⟨s, hs⟩ := (ebit_self_one _).1 hs
        obtain ⟨vs, hnet, hlen⟩ := length_nat.1 hs
        subst b' s
        change ((program.value 10 [.nat n, .tuple vs, .nat vs.length, .nat 0]).bind fun w => onOrder (primEvent .compare w (.nat 1)).2
          (fun _ => program.value 15 [.nat n, .tuple vs, .nat vs.length]) (some invalid)) = some o at h
        have h1 := guard_accept _ _ (some invalid) o hn (fun hh => hi (Option.some.inj hh)) h
        obtain ⟨cs, hcs, hcl, hv⟩ := valid_extract n vs h1.1
        refine ⟨n, cs, ?_, hv, ?_⟩
        · simp [question, hcs]
        · rw [hcs, ← hcl] at h1
          exact h1.2
      · rw [ite_eq_right hs] at h
        exact False.elim (hi (Option.some.inj h))
    · rw [ite_eq_right hnat] at h
      exact False.elim (hi (Option.some.inj h))
  · rw [ite_eq_right hl] at h
    exact False.elim (hi (Option.some.inj h))

/-- On a valid network the calculation returns the right answer. -/
theorem result_sound (n : Nat) (cs : List Cmp) (hv : valid n cs) :
 ∃ o, program.value 15 [.nat n, netVal cs, .nat cs.length] = some o ∧
  ((o = yes ∧ (∀ xs : List Nat, xs.length = n → List.Perm (run cs xs) xs ∧ List.Pairwise (fun a b => a ≤ b) (run cs xs))) ∨
   (∃ j, o = no j ∧ j < 2^n ∧ (inputBits n j).length = n ∧ binary (inputBits n j) ∧ ¬ SortedN (run cs (inputBits n j)))) := by
  rw [run_sem n cs hv]
  let mask := badAll (2^n) (runPacked cs (starts n))
  change ∃ o, program.value 14 [.nat mask, .nat (2^n)] = some o ∧ _
  by_cases hm : mask = 0
  · refine ⟨yes, ?_, Or.inl ⟨rfl, ?_⟩⟩
    · body val_answer body_answer
      simp [hm, yes]
    · exact (badAll_zero_iff_sorting n cs (starts n) hv (starts_init n) (starts_bound n)).1 hm
  · have hmask : mask < 2^(2^n) := by
      dsimp [mask]
      rw [badAll_eq_bad _ _ (bounded_runPacked _ _ _ (starts_bound n))]
      exact bad_bounded _ _ (bounded_runPacked _ _ _ (starts_bound n))
    obtain ⟨j, hj, ht, hf⟩ := find_sem n mask 0 (Nat.pos_of_ne_zero hm) hmask
    refine ⟨no j, ?_, Or.inr ⟨j, rfl, ?_⟩⟩
    · body val_answer body_answer
      simp [hm, hf, no]
    · exact badAll_setbit_witness n cs (starts n) (starts_init n) (starts_bound n) j ht

/-- Whatever the input, the allowance and the interruption: if a run returned yes or no, then the input was a question on a valid network,
and a yes means that all lists of n naturals come out sorted, a no j that input j doesn't. -/
theorem check_run_sound (σ : Schedule) (v : Value) (k : Pair) (out : Outcome)
 (hr : Runs program σ v k out) (o : Value) (ho : out.result = .returned o) (ht : o = yes ∨ ∃ j, o = no j) :
 ∃ n cs, v = question n cs ∧ valid n cs ∧
  ((o = yes ∧ (∀ xs : List Nat, xs.length = n → List.Perm (run cs xs) xs ∧ List.Pairwise (fun a b => a ≤ b) (run cs xs))) ∨
   (∃ j, o = no j ∧ j < 2^n ∧ (inputBits n j).length = n ∧ binary (inputBits n j) ∧ ¬ SortedN (run cs (inputBits n j)))) := by
  have hn : Value.none ≠ o := by rcases ht with rfl|⟨j, rfl⟩ <;> simp [Value.none, option, yes, no]
  have hi : invalid ≠ o := by rcases ht with rfl|⟨j, rfl⟩ <;> simp [invalid, yes, no]
  obtain ⟨n, cs, hv, hvalid, hres⟩ := check_extract v o hn hi (value_of_run hr ho)
  obtain ⟨o', hf, hs⟩ := result_sound n cs hvalid
  rw [hres] at hf
  have he : o = o' := Option.some.inj hf
  exact ⟨n, cs, hv, hvalid, he.symm ▸ hs⟩

/-- The program passes the checks before entry. -/
theorem admitted : program.admitted = true := by decide +kernel
theorem screened : program.screened = true := by decide +kernel

end LoomE4.Network
