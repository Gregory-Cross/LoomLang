import Prices
namespace Digit
def badAndSmall (x y : List Bool) :=
  booleanRun (· && ·) (min x.length y.length-1) x y
def badLeftOrder (x y : List Bool) :=
  leftRun x y.reverse
def badCount (x y : List Bool) := runCount (andRun x y)-1
theorem bad_and_case :
    (badAndSmall [true,true] [true,true]).1 ≠ band [true,true] [true,true] := by decide
theorem bad_left_case :
    (badLeftOrder [true] [false,true]).1 ≠ shl [true] [false,true] := by decide
theorem bad_count_case :
    badCount [false] [false] ≠ gammaTight 1 := by decide
-- Same equality-boundary semantic fault as CountedDivision.wrong_equal_control.
theorem bad_div_case :
    CountedDivision.wrongEqualStep 0 1 true ≠ step 0 1 true := by decide
theorem correct_small_boolean :
    (andRun [true,true] [true,true]).1 = [true,true] ∧
    runCount (andRun [true,true] [true,true]) = 3 := by decide
theorem correct_small_left :
    (leftRun [true] [false,true]).1 = [false,false,true] := by decide
theorem correct_small_div :
    (CountedDivision.longRun [true] [true]).1 = ([true],[false]) := by decide
theorem correct_small_product :
    ColumnCount.cTwoPass [true,true] [true,true] = ([true,false,false,true],16) := by decide
end Digit
