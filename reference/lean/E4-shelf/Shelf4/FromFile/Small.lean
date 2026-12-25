import LoomE4.CodedFile
import Shelf4.First
/-
From the bytes of a file to what its page claims, for the small programs 03 and 06 of the shelf. See ../FromFile.lean.
-/
set_option maxRecDepth 100000
namespace LoomE4.FromFile
open Written Written.Coded BothEditions

/-! ## 03: the sum 1 + 2 + … + n -/

coded_program p03 "../../../examples/03-recursive-sum/program.json"

theorem program03 : ∀ later, program p03.program p03.declarations p03.pool later = some LoomE3.First03.program.on4
  | false => by kernel
  | true => by kernel

/-- For every file that carries program 03: if a run of it returns a number, the file's input is a number n, and the answer is n(n + 1)/2. -/
theorem sum_any {bytes : ByteArray} {t : Decode.J} (ht : File bytes t) {later : Bool} (c : Carries t p03.program p03.declarations p03.pool later) {o : Outcome}
    (h : FileRuns bytes o) {m : Nat} (yes : o.result = .returned (.nat m)) : ∃ s n, FileSays bytes s ∧ s.input = .nat n ∧ m = n * (n + 1) / 2 := by
  obtain ⟨⟨P, x, k, σ⟩, hs, _, hr⟩ := run_of_carrier ht c (program03 later) h
  dsimp only at hr
  rcases runs_without_schedule hr with ⟨_, _, hi⟩ | hr
  · rw [hi] at yes; cases yes
  obtain ⟨o', _, one, paid, unpaid⟩ := First03.whole x k
  obtain rfl := one o hr
  by_cases hp : (LoomE3.First03.price (lower x)).on4 ≤ k
  · have e := (paid hp).1.symm.trans yes
    cases x with
    | nat n => cases e; exact ⟨_, n, hs, rfl, rfl⟩
    | tuple => cases e
    | case => cases e
  · obtain ⟨_, hc⟩ := unpaid hp
    simp_all

/-! ## 06: is n = 2q? -/

coded_program p06 "../../../examples/06-check-a-double/program.json"

theorem program06 : ∀ later, program p06.program p06.declarations p06.pool later = some LoomE3.ShelfDouble.program.on4
  | false => by kernel
  | true => by kernel

/-- For every file that carries program 06: if a run of it returns `truth.1(⟨⟩)`, the file's input begins with two numbers n and q, and n = 2q. -/
theorem double_any {bytes : ByteArray} {t : Decode.J} (ht : File bytes t) {later : Bool} (c : Carries t p06.program p06.declarations p06.pool later) {o : Outcome}
    (h : FileRuns bytes o) (yes : o.result = .returned (.case ⟨"truth", 2⟩ 1 (.tuple []))) :
    ∃ s n q more, FileSays bytes s ∧ lower s.input = .tuple (.nat n :: .nat q :: more) ∧ n = 2 * q := by
  obtain ⟨s, hs, _, hr⟩ := run_of_carrier ht c (program06 later) h
  obtain ⟨_, _, hr, hy⟩ := LoomE3.returned_back hr yes
  obtain ⟨n, q, more, e, hn⟩ := LoomE3.ShelfDouble.doubleRun hr hy
  exact ⟨s, n, q, more, hs, e, by omega⟩

end LoomE4.FromFile
