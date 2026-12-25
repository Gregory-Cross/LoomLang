import LoomE4.CodedFile
import Shelf4.Carry
import Shelf.Prime.Proved
/-
From the bytes of a file to what its page claims, for program 08 of the shelf. See ../FromFile.lean.
-/
set_option maxRecDepth 100000
namespace LoomE4.FromFile
open Written Written.Coded BothEditions

/-! ## 08: a number is prime -/

coded_program p08 "../../../examples/08-prime-proof-tree/program.json"
coded_file f08 "starts/08-prime-proof-tree.json"

/-- What the kernel reads out of the shelf's file. It is the same program whether the document asks for the profile of edition 4 (`later`) or for one of edition 3. -/
theorem program08 : ∀ later, program p08.program p08.declarations p08.pool later = some LoomE3.ShelfPrime.program.on4
  | false => by kernel
  | true => by kernel

/-- For every file that carries program 08: if a run of it returns `prime.0(⟨⟩)`, the file's input is a question about a number n, and n is prime. -/
theorem prime_any {bytes : ByteArray} {t : Decode.J} (ht : File bytes t) {later : Bool} (c : Carries t p08.program p08.declarations p08.pool later) {o : Outcome} (h : FileRuns bytes o)
    (yes : o.result = .returned (.case ⟨"prime", 1⟩ 0 (.tuple []))) :
    ∃ s n c, FileSays bytes s ∧ lower s.input = LoomE3.ShelfPrime.question n c ∧ LoomE3.ShelfPrime.PrimeNat n := by
  obtain ⟨s, hs, _, hr⟩ := run_of_carrier ht c (program08 later) h
  obtain ⟨_, _, hr, hy⟩ := LoomE3.returned_back hr yes
  obtain ⟨n, c, e, hn⟩ := LoomE3.ShelfPrime.primeRun _ _ _ _ hr hy
  exact ⟨s, n, c, hs, e, hn⟩

/-- What the file says. -/
theorem says08 : FileSays f08.bytes ⟨LoomE3.ShelfPrime.program.on4, f08.input, f08.allowance, none⟩ :=
  file_said (k := f08.tree) (docPool := f08.docPool) (program08 false) (by kernel) (by kernel) (by kernel) (by kernel) (by kernel) (by kernel) (by kernel)

/-- The number at the front of a question. -/
def first : LoomE3.Value → Nat
  | .tuple (.nat n :: _) => n
  | _ => 0

/-- If a run of this file returns `prime.0(⟨⟩)`, 7 is prime. -/
theorem prime_file {o : Outcome} (h : FileRuns f08.bytes o) (yes : o.result = .returned (.case ⟨"prime", 1⟩ 0 (.tuple []))) : LoomE3.ShelfPrime.PrimeNat 7 := by
  obtain ⟨_, _, hr, hy⟩ := LoomE3.returned_back (run_of_file says08 h) yes
  obtain ⟨n, c, e, hn⟩ := LoomE3.ShelfPrime.primeRun _ _ _ _ hr hy
  have : first (lower f08.input) = 7 := by rfl
  rw [show lower f08.input = _ from e] at this
  exact this ▸ hn

end LoomE4.FromFile
