import Shelf4.Network.Input
import Shelf4.Network.Search
/-
What the definitions 11, 12, 13 and 15 return for a valid network: the mathematics of `Zeros`, `Columns` and `Search`.
-/
namespace LoomE4.Network

theorem get_net (cs : List Cmp) (i : Nat) (hi : i < cs.length) :
    (getEvent (netVal cs) (.nat i)).2 = cmpVal cs[i] := by
  simp [netVal, get_nat, hi]

theorem apply_from (n : Nat) (cs : List Cmp) (k : Nat) (xs : List Nat)
 (hv : valid n cs) (hx : xs.length = n) (hk : k ≤ cs.length) :
  program.value 11 [linked xs, netVal cs, .nat cs.length, .nat k] = some (linked (runPacked (cs.drop k) xs)) := by
  body val_apply body_apply
  by_cases he : k = cs.length
  · subst k
    simp [runPacked]
  · have hkl : k < cs.length := by omega
    simp only [he, ite_false, Nat.reduceEqDiff, get_net cs k hkl]
    have hmem : cs[k] ∈ cs := List.getElem_mem _
    obtain ⟨hi, hj⟩ := hv _ hmem
    have hi' : cs[k].1 < xs.length := by omega
    have hj' : cs[k].2 < xs.length := by omega
    simp only [cmpVal, getEvent, List.getElem?_cons_zero, List.getElem?_cons_succ]
    rw [step_sem xs _ _ hi' hj']
    simp only [Option.bind_some]
    rw [apply_from n cs (k+1) _ hv (by simp; exact hx) (by omega)]
    rw [List.drop_eq_getElem_cons hkl]
    rfl
termination_by cs.length-k
decreasing_by omega

theorem bad_sem (xs : List Nat) (m a : Nat) :
  program.value 12 [linked xs, .nat xs.length, .nat (2^m-1), .nat a] =
    some (.nat (a ||| badAll m xs)) := by
  induction xs generalizing a with
  | nil => body val_bad body_bad; simp [badAll]
  | cons x xs ih =>
    cases xs with
    | nil => body val_bad body_bad; simp [badAll]
    | cons y ys =>
      body val_bad body_bad
      simp only [List.length_cons, show ¬ys.length+1+1 < 2 by omega, ite_false, Nat.reduceEqDiff,
        linked_head, linked_tail, Nat.add_sub_cancel, bxor_nat, band_nat, bor_nat]
      rw [← show (y::ys).length = ys.length+1 by rfl]
      rw [ih]
      simp [badAll, Nat.or_assoc]

theorem div_half (k : Nat) : 2^(k+1) >>> 1 = 2^k := by
 rw [Nat.pow_succ, Nat.shiftRight_eq_div_pow]
 simp

theorem find_value (k mask lo : Nat) :
    program.value 13 [.nat mask, .nat (2^k), .nat lo] = some (.nat (findMask k mask lo)) := by
  induction k generalizing mask lo with
  | zero =>
    body val_find body_find
    rfl
  | succ k ih =>
    have hp : 2^(k+1) ≠ 1 := by have hh := Nat.two_pow_pos k; rw [Nat.pow_succ]; omega
    body val_find body_find
    simp only [hp, ite_false, Nat.reduceEqDiff, div_half,
        Nat.and_two_pow_sub_one_eq_mod]
    rw [findMask, Nat.and_two_pow_sub_one_eq_mod]
    by_cases h : mask%2^(2^k) = 0 <;> simp [h, ih]

theorem find_sem (k mask lo : Nat) (hn : 0 < mask) (hb : mask < 2^(2^k)) :
 ∃ j, j < 2^k ∧ mask.testBit j = true ∧
     program.value 13 [.nat mask, .nat (2^k), .nat lo] = some (.nat (lo+j)) := by
 obtain ⟨j, hj, he, ht⟩ := findMask_correct k mask lo hn hb
 exact ⟨j, hj, ht, by rw [find_value, he]⟩

theorem starts_init (n : Nat) : initial n (starts n) := by
 refine ⟨by simp [starts], fun j hj => ?_⟩
 simp only [bitAt, inputBits, starts, List.map_map]
 apply List.map_congr_left
 intro i hi
 have hin : i < n := by simpa using hi
 simp [bit, Function.comp_apply, makeColumn_correct n i hin j, hj]

theorem starts_bound (n : Nat) : bounded (2^n) (starts n) := by
 intro i
 by_cases hi : i < n
 · have hh : (read (starts n) i) = makeColumn n i := by
     rw [read, starts, List.getD_eq_getElem?_getD, List.getElem?_map, List.getElem?_range hi]
     rfl
   rw [hh]
   exact column_bounded (makeColumn_correct n i hi)
 · have hh : (read (starts n) i) = 0 := by
     have hn : (List.range n)[i]? = none := List.getElem?_eq_none (by simpa using Nat.le_of_not_gt hi)
     rw [read, starts, List.getD_eq_getElem?_getD, List.getElem?_map, hn]
     rfl
   rw [hh]; exact Nat.two_pow_pos _

theorem run_sem (n : Nat) (cs : List Cmp) (hv : valid n cs) :
 program.value 15 [.nat n, netVal cs, .nat cs.length] =
   program.value 14 [.nat (badAll (2^n) (runPacked cs (starts n))), .nat (2^n)] := by
 body val_run body_run
 have hb := build_sem n n []
 change program.value 6 [.nat n, .nat (2^n), .tuple []] = some (linked ((List.range n).map (makeColumn n) ++ [])) at hb
 rw [hb]
 simp only [List.append_nil, Option.bind_some, show (List.range n).map (makeColumn n) = starts n by rfl]
 rw [apply_from n cs 0 (starts n) hv (by simp [starts]) (Nat.zero_le _)]
 simp only [List.drop_zero, Option.bind_some]
 have hlen : (runPacked cs (starts n)).length = n := by simp [starts]
 have hbad := bad_sem (runPacked cs (starts n)) (2^n) 0
 rw [hlen] at hbad
 rw [hbad]
 simp

end LoomE4.Network
