import Sieve604
import FoldSpec604
namespace Sieve604.SWAR

def pack (h : Nat) : List Nat → Nat
  | [] => 0
  | a::l => a + 2^h*pack h l

def evens : List Nat → List Nat
  | [] => []
  | [a] => [a]
  | a::_::xs => a::evens xs

def pairSums : List Nat → List Nat
  | [] => []
  | [a] => [a]
  | a::b::xs => (a+b)::pairSums xs

def Bounded (h : Nat) (xs : List Nat) : Prop := ∀ x, x∈xs → x < 2^h

def Counts (h : Nat) (xs : List Nat) : Prop := ∀ x, x∈xs → x≤h

def MaskPrefix (h m l : Nat) : Prop :=
  ∀ k, k<h*l → m.testBit k = decide (k%(h+h)<h)

theorem pack_pair (h a b : Nat) (xs : List Nat) :
    pack h (a::b::xs) = (2^(h+h)*pack h xs)+(2^h*b+a) := by
  simp only [pack,Nat.pow_add,Nat.mul_add,Nat.mul_assoc]
  omega

theorem low_pair_lt {h a b : Nat} (ha : a<2^h) (hb : b<2^h) :
    2^h*b+a<2^(h+h) := by
  rw [Nat.pow_add]
  have hm := Nat.mul_le_mul_left (2^h) (show b+1≤2^h by omega)
  rw [Nat.mul_succ] at hm
  omega

theorem and_split (s x a m : Nat) (ha : a<2^s) :
    (2^s*x+a) &&& m = 2^s*(x&&&(m>>>s)) + (a&&&m) := by
  have hlow : a&&&m<2^s := Nat.lt_of_le_of_lt Nat.and_le_left ha
  apply Nat.eq_of_testBit_eq
  intro k
  rw [Nat.testBit_and,Nat.testBit_two_pow_mul_add _ ha,
    Nat.testBit_two_pow_mul_add _ hlow]
  by_cases hk:k<s
  · simp [hk,Nat.testBit_and]
  · have hge : s≤k := by omega
    simp only [hk,ite_false,Nat.testBit_and,Nat.testBit_shiftRight]
    congr 1
    congr 1
    omega

theorem low_one (h a m : Nat) (ha : a<2^h) (hm : MaskPrefix h m 1) :
    a&&&m=a := by
  apply Nat.eq_of_testBit_eq
  intro k
  rw [Nat.testBit_and]
  by_cases hk:k<h
  · have hk2 : k<h+h := by omega
    rw [hm k (by simpa using hk)]
    simp [Nat.mod_eq_of_lt hk2,hk]
  · have haz : a.testBit k=false :=
      Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le ha
        (Nat.pow_le_pow_right (by decide) (by omega)))
    simp [haz]

theorem low_pair (h a b m : Nat) (ha : a<2^h) (hb : b<2^h)
    (hm : MaskPrefix h m 2) :
    (2^h*b+a)&&&m=a := by
  apply Nat.eq_of_testBit_eq
  intro k
  rw [Nat.testBit_and,Nat.testBit_two_pow_mul_add _ ha]
  by_cases hk:k<h
  · have hk2 : k<h+h := by omega
    rw [hm k (by omega)]
    simp [Nat.mod_eq_of_lt hk2,hk]
  · have haz : a.testBit k=false :=
      Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le ha
        (Nat.pow_le_pow_right (by decide) (by omega)))
    by_cases hk2:k<h+h
    · rw [hm k (by omega)]
      simp [Nat.mod_eq_of_lt hk2,hk,haz]
    · have hbz : b.testBit (k-h)=false :=
        Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le hb
          (Nat.pow_le_pow_right (by decide) (by omega)))
      simp [hk,haz,hbz]

theorem prefix_shorter {h m l j : Nat} (hm : MaskPrefix h m l) (hj : j≤l) :
    MaskPrefix h m j := by
  intro k hk
  exact hm k (Nat.lt_of_lt_of_le hk (Nat.mul_le_mul_left h hj))

theorem prefix_shift (h m l : Nat) (hm : MaskPrefix h m (l+2)) :
    MaskPrefix h (m>>>(h+h)) l := by
  intro k hk
  rw [Nat.testBit_shiftRight]
  have ht : h+h+k<h*(l+2) := by
    rw [Nat.mul_add,Nat.mul_two]
    omega
  rw [hm _ ht, Nat.add_mod]
  simp

theorem even_mask (h m : Nat) (xs : List Nat)
    (hb : Bounded h xs) (hm : MaskPrefix h m xs.length) :
    pack h xs &&& m = pack (h+h) (evens xs) := by
  match xs with
  | [] => simp [pack,evens]
  | [a] =>
      have ha := hb a (by simp)
      have hm1 : MaskPrefix h m 1 := by simpa using hm
      simpa [pack,evens] using low_one h a m ha hm1
  | a::b::xs =>
      have ha := hb a (by simp)
      have hbb := hb b (by simp)
      have hrest : Bounded h xs := fun x hx => hb x (by simp [hx])
      have hms : MaskPrefix h (m>>>(h+h)) xs.length := by
        apply prefix_shift
        simpa [List.length_cons, Nat.add_assoc] using hm
      have hm2 : MaskPrefix h m 2 := prefix_shorter hm (by simp)
      rw [pack_pair, and_split _ _ _ _ (low_pair_lt ha hbb),
        low_pair h a b m ha hbb hm2,
        even_mask h (m>>>(h+h)) xs hrest hms]
      simp only [evens,pack]
      omega
termination_by xs.length

theorem shift_pack (h : Nat) (xs : List Nat) (hb : Bounded h xs) :
    pack h xs>>>h = pack h xs.tail := by
  cases xs with
  | nil => simp [pack]
  | cons a xs =>
      have ha := hb a (by simp)
      simp only [pack,List.tail_cons,Nat.shiftRight_eq_div_pow]
      rw [Nat.add_comm, Nat.mul_add_div (Nat.two_pow_pos _), Nat.div_eq_of_lt ha, Nat.add_zero]

theorem evens_cons (a : Nat) (xs : List Nat) : evens (a::xs)=a::evens xs.tail := by
  cases xs <;> rfl

theorem pack_pair_sum (h : Nat) (xs : List Nat) :
    pack (h+h) (evens xs) + pack (h+h) (evens xs.tail) =
      pack (h+h) (pairSums xs) := by
  match xs with
  | [] => simp [pack,evens,pairSums]
  | [a] => simp [pack,evens,pairSums]
  | a::b::xs =>
      simp only [List.tail_cons,evens,pairSums,pack]
      rw [evens_cons b xs]
      simp only [pack]
      calc
        _ = a+b + 2^(h+h)*(pack (h+h) (evens xs)+pack (h+h) (evens xs.tail)) := by
              rw [Nat.mul_add]; omega
        _ = _ := by rw [pack_pair_sum h xs]
termination_by xs.length

theorem pair_stage (h m : Nat) (xs : List Nat)
    (hb : Bounded h xs) (hm : MaskPrefix h m xs.length) :
    (pack h xs &&& m)+((pack h xs>>>h)&&& m) = pack (h+h) (pairSums xs) := by
  rw [even_mask h m xs hb hm,shift_pack h xs hb]
  have ht : Bounded h xs.tail := fun x hx => hb x (List.mem_of_mem_tail hx)
  have hm' : MaskPrefix h m xs.tail.length := prefix_shorter hm (by cases xs <;> simp)
  rw [even_mask h m xs.tail ht hm',pack_pair_sum]

end Sieve604.SWAR
#print axioms Sieve604.SWAR.pair_stage
