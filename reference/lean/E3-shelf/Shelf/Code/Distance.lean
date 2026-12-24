import Shelf.Loops
/-
A binary code and its least distance; and that the least number of ones in a word other than zero is the least distance.
No Loom in this file.
-/
namespace LoomE3.ShelfCode

/-! ## What the theorem speaks of -/

/-- w has n places, each 0 or 1. -/
def Binary (n : Nat) (w : List Nat) : Prop := w.length = n ∧ ∀ b ∈ w, b = 0 ∨ b = 1

/-- The sum of the rows r with S r, place by place, where 1 + 1 is 0: a word of n places. With no row chosen it is 0…0.
The *words of the code* are `word n G S` for all choices S. -/
def word (n : Nat) (G : List (List Nat)) (S : Nat → Bool) : List Nat :=
  (List.range n).map fun i => sumTo (fun r => if S r then at_ (G[r]?.getD []) i else 0) G.length % 2

/-- In how many places the words x and y differ. -/
def distance (x y : List Nat) : Nat := count (fun i => at_ x i ≠ at_ y i) x.length

/-- d is the least distance of the code: some two different words differ in exactly d places, and any two in at least d. -/
def Least (n : Nat) (G : List (List Nat)) (d : Nat) : Prop :=
  (∃ S T, word n G S ≠ word n G T ∧ distance (word n G S) (word n G T) = d) ∧
  ∀ S T, word n G S ≠ word n G T → d ≤ distance (word n G S) (word n G T)

/-! ## From the ones in a word to the distance -/

/-- Place i of the sum of the chosen ones among the first j rows. -/
def part (G : List (List Nat)) (S : Nat → Bool) (i j : Nat) : Nat := sumTo (fun r => if S r then at_ (G[r]?.getD []) i else 0) j % 2
/-- How many ones the sum of the chosen rows has. -/
def ones (n : Nat) (G : List (List Nat)) (S : Nat → Bool) : Nat := sumTo (fun i => part G S i G.length) n

theorem part_lt {G S i j} : part G S i j < 2 := Nat.mod_lt _ (by omega)
theorem part_succ {G S i j} : part G S i (j + 1) = (part G S i j + if S j then at_ (G[j]?.getD []) i else 0) % 2 := by
  simp only [part, sumTo_succ]; omega

/-- Adding two sums is choosing the rows that one of them has and the other hasn't. -/
theorem part_xor {G S T i j} : part G (fun r => S r != T r) i j = (part G S i j + part G T i j) % 2 := by
  induction j with
  | zero => rfl
  | succ j ih => rw [part_succ, part_succ, part_succ, ih]; cases S j <;> cases T j <;> simp <;> omega

theorem at_word {n G S i} (h : i < n) : at_ (word n G S) i = part G S i G.length := by simp [at_, word, part, h]

theorem distance_ones {n G S T} : distance (word n G S) (word n G T) = ones n G fun r => S r != T r := by
  rw [distance, ← sumTo_count, ones, show (word n G S).length = n by simp [word]]
  refine sumTo_congr fun i hi => ?_
  rw [at_word hi, at_word hi, part_xor]
  have := @part_lt G S i G.length; have := @part_lt G T i G.length
  split <;> omega

theorem same_word {n G S T} : ones n G (fun r => S r != T r) = 0 ↔ word n G S = word n G T := by
  rw [ones, sumTo_eq_zero]
  constructor
  · intro h
    refine List.map_congr_left fun i hi => ?_
    have h := h i (List.mem_range.1 hi)
    rw [part_xor] at h
    have := @part_lt G S i G.length; have := @part_lt G T i G.length
    show part G S i G.length = part G T i G.length
    omega
  · intro h i hi
    rw [part_xor, ← at_word hi, ← at_word hi, h]; omega

/-- If some sum of rows has d ones, d > 0, and each has none or at least d, then d is the least distance. -/
theorem least_of_ones {n G d S} (hd : 0 < d) (hS : ones n G S = d) (h : ∀ T, ones n G T = 0 ∨ d ≤ ones n G T) : Least n G d := by
  refine ⟨⟨S, fun _ => false, ?_, ?_⟩, fun S T hne => ?_⟩
  · rw [Ne, ← same_word]; simp only [Bool.bne_false]; exact fun h => by have := hS.symm.trans h; omega
  · rw [distance_ones]; simpa using hS
  · rw [distance_ones]
    exact (h _).resolve_left fun h => hne (same_word.1 h)

end LoomE3.ShelfCode
