import Construct
namespace Construct

theorem inv_snoc (xs : List Nat) (x : Nat) :
    inversionNumber (xs ++ [x]) = inversionNumber xs + (xs.filter (x < ·)).length := by
  induction xs with
  | nil => rfl
  | cons a xs ih =>
    change (List.filter (fun y => decide (y < a)) (xs ++ [x])).length + inversionNumber (xs ++ [x]) =
      ((List.filter (fun y => decide (y < a)) xs).length + inversionNumber xs) +
        (List.filter (fun y => decide (x < y)) (a::xs)).length
    rw [List.filter_append, List.length_append, ih]
    by_cases h : x < a
    · have hf : List.filter (fun y => decide (y < a)) [x] = [x] := by simp only [List.filter_cons,List.filter_nil,h,decide_true,if_true]
      have hg : List.filter (fun y => decide (x < y)) (a::xs) = a :: (xs.filter fun y => decide (x < y)) := by simp only [List.filter_cons,h,decide_true,if_true]
      rw [hf,hg]
      simp only [List.length_cons,List.length_nil]
      omega
    · have hf : List.filter (fun y => decide (y < a)) [x] = [] := by simp only [List.filter_cons,List.filter_nil,h,decide_false,Bool.false_eq_true,if_false]
      have hg : List.filter (fun y => decide (x < y)) (a::xs) = (xs.filter fun y => decide (x < y)) := by simp only [List.filter_cons,h,decide_false,Bool.false_eq_true,if_false]
      rw [hf,hg]
      simp only [List.length_nil, Nat.add_zero, Nat.add_assoc]
#print axioms inv_snoc
end Construct
