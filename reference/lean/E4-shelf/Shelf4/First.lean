import Shelf.First
import Shelf.Double
import Shelf4.Carry
/-
Programs 01 to 05 of the shelf on edition 4. They are written for edition 3 and proved in ../E3-shelf/Shelf/First.lean; `Returns.carry` brings the
proofs over. `lower` reads a value of edition 4 as one of edition 3, and `lift` undoes that; nothing is lost either way. checks/Audit.lean says
each statement in the words of edition 4.
-/
open BothEditions

namespace LoomE4.First01
theorem whole (y : Value) : Returns LoomE3.First01.program.on4 y (lift (LoomE3.First01.answer (lower y))) (LoomE3.First01.price (lower y)).on4 :=
  LoomE3.Returns.carry LoomE3.First01.whole y
theorem enters (y : Value) : LoomE3.First01.program.on4.enters none y = y.ok LoomE3.First01.program.on4 := by
  simp [Program.enters, show LoomE3.First01.program.on4.admitted = true by decide, show LoomE3.First01.program.on4.screened = true by decide, Program.scheduleOk]
end LoomE4.First01

namespace LoomE4.First02
theorem whole (y : Value) : Returns LoomE3.First02.program.on4 y (lift (LoomE3.First02.answer (lower y))) (LoomE3.First02.price (lower y)).on4 :=
  LoomE3.Returns.carry LoomE3.First02.whole y
theorem enters (y : Value) : LoomE3.First02.program.on4.enters none y = y.ok LoomE3.First02.program.on4 := by
  simp [Program.enters, show LoomE3.First02.program.on4.admitted = true by decide, show LoomE3.First02.program.on4.screened = true by decide, Program.scheduleOk]
end LoomE4.First02

namespace LoomE4.First03
theorem whole (y : Value) : Returns LoomE3.First03.program.on4 y (lift (LoomE3.First03.answer (lower y))) (LoomE3.First03.price (lower y)).on4 :=
  LoomE3.Returns.carry LoomE3.First03.whole y
theorem enters (y : Value) : LoomE3.First03.program.on4.enters none y = y.ok LoomE3.First03.program.on4 := by
  simp [Program.enters, show LoomE3.First03.program.on4.admitted = true by decide, show LoomE3.First03.program.on4.screened = true by decide, Program.scheduleOk]
end LoomE4.First03

namespace LoomE4.First04
theorem whole (y : Value) : Returns LoomE3.First04.program.on4 y (lift (LoomE3.First04.answer (lower y))) (LoomE3.First04.price (lower y)).on4 :=
  LoomE3.Returns.carry LoomE3.First04.whole y
theorem enters (y : Value) : LoomE3.First04.program.on4.enters none y = y.ok LoomE3.First04.program.on4 := by
  simp [Program.enters, show LoomE3.First04.program.on4.admitted = true by decide, show LoomE3.First04.program.on4.screened = true by decide, Program.scheduleOk]
/-- The sum, and none for everything else, in edition 4's values. -/
theorem answer_numbers (ns : List Nat) : lift (LoomE3.First04.answer (lower (.tuple (ns.map .nat)))) = .nat ns.sum := by
  rw [lower_tuple, List.map_map]; exact congrArg lift (LoomE3.First04.answer_numbers ns)
theorem otherwise (y : Value) (h : ¬ ∃ ns : List Nat, y = .tuple (ns.map .nat)) : lift (LoomE3.First04.answer (lower y)) = .none := by
  rw [LoomE3.First04.otherwise]; rfl
  rintro ⟨ns, e⟩
  exact h ⟨ns, by rw [← lift_lower y, e, lift_tuple, List.map_map]; rfl⟩
end LoomE4.First04

namespace LoomE4.First05
theorem whole (y : Value) : Returns LoomE3.First05.program.on4 y (lift (LoomE3.First05.answer (lower y))) ⟨4, 0⟩ :=
  LoomE3.Returns.carry (p := fun _ => ⟨4, 0⟩) LoomE3.First05.whole y
theorem enters (y : Value) : LoomE3.First05.program.on4.enters none y = y.ok LoomE3.First05.program.on4 := by
  simp [Program.enters, show LoomE3.First05.program.on4.admitted = true by decide, show LoomE3.First05.program.on4.screened = true by decide, Program.scheduleOk]
end LoomE4.First05

/-- And so with any other: the yes of program 06 is right on edition 4 too. -/
example {σ : LoomE4.Schedule} {y : LoomE4.Value} {k : LoomE4.Pair} {o : LoomE4.Outcome}
    (h : LoomE4.Runs LoomE3.ShelfDouble.program.on4 σ y k o) (hy : o.result = .returned (.case ⟨"truth", 2⟩ 1 (.tuple []))) :
    ∃ n q more, lower y = LoomE3.ShelfDouble.input n q more ∧ n = q + q :=
  let ⟨_, _, h, hr⟩ := LoomE3.returned_back h hy; LoomE3.ShelfDouble.doubleRun h hr
