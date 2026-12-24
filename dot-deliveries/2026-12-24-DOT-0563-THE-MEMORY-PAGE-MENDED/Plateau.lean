import Std

def scan (L : Nat) : List Nat → List Nat × Option Nat
  | [] => ([], none)
  | x :: xs => if x ≤ L then
      let (ys, f) := scan L xs
      (x :: ys, f)
    else ([], some x)

def maxReq : List Nat → Nat
  | [] => 0
  | x :: xs => max x (maxReq xs)

theorem bounded (L : Nat) (xs : List Nat) :
    maxReq xs ≤ L ↔ ∀ x ∈ xs, x ≤ L := by
  induction xs with
  | nil => simp [maxReq]
  | cons x xs ih => simp [maxReq, Nat.max_le, ih]

theorem complete (L : Nat) (xs : List Nat)
    (h : maxReq xs ≤ L) : scan L xs = (xs, none) := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    have hx : x ≤ L := (bounded L (x::xs)).mp h x (by simp)
    have ht : maxReq xs ≤ L := (bounded L xs).mpr
      (fun y hy => (bounded L (x::xs)).mp h y (by simp [hy]))
    simp [scan, hx, ih ht]

theorem refusal (L : Nat) (xs ys : List Nat) (F : Nat)
    (h : maxReq xs ≤ L) (bad : L < F) :
    scan L (xs ++ F :: ys) = (xs, some F) := by
  induction xs with
  | nil => simp [scan, Nat.not_le.mpr bad]
  | cons x xs ih =>
    have hx : x ≤ L := (bounded L (x::xs)).mp h x (by simp)
    have ht : maxReq xs ≤ L := (bounded L xs).mpr
      (fun y hy => (bounded L (x::xs)).mp h y (by simp [hy]))
    simp [scan, hx, ih ht]

theorem refusal_plateau (M F L' : Nat) (xs ys : List Nat)
    (hm : M = maxReq xs) (lo : M ≤ L') (hi : L' < F) :
    scan L' (xs ++ F :: ys) = (xs, some F) :=
  refusal L' xs ys F (hm ▸ lo) hi

theorem complete_iff (L : Nat) (xs : List Nat) :
    scan L xs = (xs, none) ↔ maxReq xs ≤ L := by
  constructor
  · induction xs with
    | nil => simp [maxReq]
    | cons x xs ih =>
      rw [scan]
      split
      · rename_i hx
        intro h
        cases he : scan L xs with
        | mk ys f =>
          simp [he] at h
          have ht : maxReq xs ≤ L := ih (by rw [he]; simp [h.1,h.2])
          simp [maxReq,Nat.max_le,hx,ht]
      · simp
  · exact complete L xs

#print axioms refusal_plateau
#print axioms complete_iff
