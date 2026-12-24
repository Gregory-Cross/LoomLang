import Swar604
namespace Sieve604.SWAR

def ExactLen (h n l : Nat) : Prop :=
  n≤h*l ∧ ∀ i, i<l → h*i<n

theorem pair_length (xs : List Nat) :
    2*(pairSums xs).length=xs.length ∨ 2*(pairSums xs).length=xs.length+1 := by
  match xs with
  | [] => simp [pairSums]
  | [a] => simp [pairSums]
  | a::b::xs =>
      have h := pair_length xs
      simp only [pairSums,List.length_cons]
      rcases h with h|h
      · left; omega
      · right; omega
termination_by xs.length

theorem pair_exactLen {h n : Nat} (xs : List Nat) (he : ExactLen h n xs.length) :
    ExactLen (h+h) n (pairSums xs).length := by
  have hx := pair_length xs
  have hle : xs.length≤2*(pairSums xs).length := by rcases hx <;> omega
  constructor
  · have hm := Nat.mul_le_mul_left h hle
    have hid : h*(2*(pairSums xs).length) = (h+h)*(pairSums xs).length := by
      rw [←Nat.mul_assoc,Nat.mul_two]
    rw [hid] at hm
    exact Nat.le_trans he.1 hm
  · intro i hi
    have hix : 2*i<xs.length := by rcases hx <;> omega
    have hm := he.2 (2*i) hix
    rwa [←Nat.mul_assoc,Nat.mul_two] at hm

theorem pair_counts (h : Nat) (xs : List Nat) (hc : Counts h xs) :
    Counts (h+h) (pairSums xs) := by
  match xs with
  | [] => simp [Counts,pairSums]
  | [a] =>
      intro x hx
      have ha := hc a (by simp)
      simp [pairSums] at hx
      omega
  | a::b::xs =>
      have hr : Counts h xs := fun x hx => hc x (by simp [hx])
      have ha := hc a (by simp)
      have hb := hc b (by simp)
      intro x hx
      simp only [pairSums,List.mem_cons] at hx
      rcases hx with he|ht
      · omega
      · exact pair_counts h xs hr x ht
termination_by xs.length

theorem pair_sum (xs : List Nat) : (pairSums xs).sum=xs.sum := by
  match xs with
  | [] => rfl
  | [a] => rfl
  | a::b::xs =>
      simp only [pairSums,List.sum_cons,pair_sum xs]
      omega
termination_by xs.length

theorem counts_bounded {h : Nat} {xs : List Nat} (hc : Counts h xs) :
    Bounded h xs := fun x hx => Nat.lt_of_le_of_lt (hc x hx) Nat.lt_two_pow_self

theorem prefix_for_lanes {h n l : Nat} (hh:0<h) (he:ExactLen h n l) :
    MaskPrefix h (Periodic604.repeatMask (2^h-1) (h+h) n) l := by
  obtain ⟨span,hspan,hd,hb⟩ := Periodic604.repeated (h+h) (h+h) n
    (2^h-1) (fun r => decide (r<h)) (by omega) (Nat.dvd_refl _)
    (Periodic604.seed_low h hh)
  obtain ⟨q,hq⟩ := hd
  have hspanEq : span=h*(q+q) := by rw [hq,Nat.add_mul,Nat.mul_add]
  have hlen : l≤q+q := by
    by_cases hl : l≤q+q
    · exact hl
    · have hx := he.2 (q+q) (by omega)
      omega
  have hcover : h*l≤span := by
    rw [hspanEq]
    exact Nat.mul_le_mul_left h hlen
  intro k hk
  rw [hb k]
  simp [show k<span by omega]

theorem fold_pack (n h : Nat) (xs : List Nat) (hh:0<h)
    (hc : Counts h xs) (he : ExactLen h n xs.length) :
    Fold604.fold (pack h xs) h n = xs.sum := by
  rw [Fold604.fold]
  by_cases hhn:h<n
  · rw [if_pos ⟨hh,hhn⟩]
    have hp := prefix_for_lanes hh he
    dsimp only
    rw [pair_stage h _ xs (counts_bounded hc) hp]
    rw [fold_pack n (h+h) (pairSums xs) (by omega)
       (pair_counts h xs hc) (pair_exactLen xs he), pair_sum]
  · rw [if_neg (by intro h; exact hhn h.2)]
    have hl : xs.length≤1 := by
      by_cases hxl:xs.length≤1
      · exact hxl
      · have hi := he.2 1 (by omega)
        rw [Nat.mul_one] at hi
        omega
    cases xs with
    | nil => rfl
    | cons a xs =>
        cases xs with
        | nil => simp [pack]
        | cons b xs => simp at hl
termination_by n-h
decreasing_by omega

def bits : Nat → Nat → List Nat
  | 0,_ => []
  | n+1,z => (z%2)::bits n (z/2)

theorem bits_length (n z : Nat) : (bits n z).length=n := by
  induction n generalizing z with
  | zero => rfl
  | succ n ih => simp [bits,ih]

theorem bits_counts (n z : Nat) : Counts 1 (bits n z) := by
  induction n generalizing z with
  | zero => simp [Counts,bits]
  | succ n ih =>
      intro x hx
      simp only [bits,List.mem_cons] at hx
      rcases hx with he|ht
      · have hm := Nat.mod_lt z (by decide : 0<2)
        omega
      · exact ih (z/2) x ht

theorem pack_bits (n z : Nat) (hz : z<2^n) : pack 1 (bits n z)=z := by
  induction n generalizing z with
  | zero => simp at hz; simp [pack,bits,hz]
  | succ n ih =>
      have hd : z/2<2^n := by
        rw [Nat.div_lt_iff_lt_mul (by decide)]
        simpa [Nat.pow_succ] using hz
      simp only [bits,pack,show 2^1=2 by decide,ih _ hd]
      have hm := Nat.div_add_mod z 2
      omega

theorem low_bit_count (n z : Nat) : bitCount (n+1) z =
    (if z.testBit 0 then 1 else 0)+bitCount n (z>>>1) := by
  induction n with
  | zero => simp [bitCount]
  | succ n ih =>
      simp only [bitCount]
      rw [show bitCount n z + (if z.testBit n then 1 else 0)
        = (if z.testBit 0 then 1 else 0)+bitCount n (z>>>1) by
          exact ih]
      rw [Nat.testBit_shiftRight]
      rw [Nat.add_comm 1 n]
      omega

theorem bits_sum (n z : Nat) : (bits n z).sum=bitCount n z := by
  induction n generalizing z with
  | zero => rfl
  | succ n ih =>
      simp only [bits,List.sum_cons,ih]
      rw [low_bit_count,Nat.testBit_zero,Nat.shiftRight_eq_div_pow]
      simp only [decide_eq_true_eq,Nat.pow_one]
      have hm := Nat.mod_lt z (by decide : 0<2)
      split <;> omega

theorem fold_correct (n z : Nat) (hz:z<2^n) :
    Fold604.fold z 1 n = bitCount n z := by
  have he : ExactLen 1 n (bits n z).length := by
    rw [bits_length]
    simp [ExactLen]
  rw [← pack_bits n z hz,fold_pack n 1 (bits n z) (by decide)
    (bits_counts n z) he,bits_sum]
  rw [pack_bits n z hz]

end Sieve604.SWAR
#print axioms Sieve604.SWAR.fold_correct
