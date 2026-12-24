import Shelf4.First
import LoomE4.Renamed
/- In edition 4, from the same text by one `borrow`: 01 under other names behind a definition with two of the new operations, and the same with one digit changed, which must not pass.
   Run in reference/lean/E4-shelf after `lake build`: lake env lean PATH/Four.lean -/
open BothEditions
namespace LoomE4
def seven : Def := ⟨"seven", 2, .plain (.prim ⟨"seven","a"⟩ .mul (.loc ⟨"seven","b"⟩ 0) (.prim ⟨"seven","c"⟩ .shl (.loc ⟨"seven","d"⟩ 1) (.lit ⟨"seven","e"⟩ (.nat 1))))⟩
def plus (n : Nat) : Program := ⟨[], [seven, ⟨"plus", 1, .plain (.prim ⟨"plus","s"⟩ .add (.loc ⟨"plus","x"⟩ 0) (.lit ⟨"plus","two"⟩ (.nat n)))⟩], 1⟩
theorem fourSame : Alike { place := fun _ => 1 } LoomE3.First01.program.on4 (plus 2) := ⟨rfl, by cbv⟩
theorem fourWhole (y : Value) : Returns (plus 2) y (lift (LoomE3.First01.answer (lower y))) (LoomE3.First01.price (lower y)).on4 := returns_after fourSame (First01.whole y)
example : ¬ Alike { place := fun _ => 1 } LoomE3.First01.program.on4 (plus 3) := fun h => absurd h.2 (by cbv; simp)
#print axioms fourWhole
end LoomE4
