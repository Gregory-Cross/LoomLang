import Counts
namespace Digit
def badAnd (x y : List Bool) := bor x y
def badMul (x y : List Bool) := canon ((columns (coeff x) (coeff y)).map (fun n => decide (n%2=1)))
def badStep (s d : Nat) (b : Bool) : Bool × Nat :=
  let z := 2*s+bit b
  if d < z then (true,z-d) else (false,z)
theorem wrongAnd : value (badAnd [false] [true]) ≠ 0 := by decide
theorem wrongMul : value (badMul [true,true] [true,true]) ≠ 9 := by decide
theorem wrongStep : ¬ (badStep 1 3 true).2 < 3 := by decide
theorem correction19 : divmod [true,true,false,false,true] [true,true] =
    ([false,true,true],[true]) := by decide
theorem equality_restored : step 1 3 true = (true,0) := by decide
theorem zero_divisor : divmod [true,false,true] [false] = ([false],[true,false,true]) := by decide
end Digit
