import Lean.Elab.Command
import Proved.ParityWrong
import Proved.TupleSumWrong
import Proved.Examples
import LoomE3.Decode
/-
Prints the axioms of every theorem that the report names, checks every declaration of these files for axioms, and
compares the two programs with what the reader of the text makes of the documents that the evaluator was given.
-/
open Lean Elab Command LoomE3

#print axioms cut_iff_short
#print axioms cut_axis
#print axioms price_work_pos
#print axioms returns_of_price
#print axioms program_returns_whole
#print axioms Returns.unique
#print axioms returns_of_runFor
#print axioms bits_double
#print axioms sum_bits
#print axioms Parity.admitted
#print axioms Parity.computes
#print axioms Parity.correct
#print axioms Parity.workShort
#print axioms Parity.constructionShort
#print axioms Parity.whole
#print axioms Parity.enters
#print axioms Parity.not_a_number
#print axioms Parity.fullPrice_sum
#print axioms Parity.construction_closed
#print axioms Parity.work_bound
#print axioms Parity.table
#print axioms ParityWrong.wrongBase_fails
#print axioms ParityWrong.wrongStep_fails
#print axioms ParityWrong.wrongReturn_fails
#print axioms ParityWrong.dear_fails
#print axioms TupleSum.any_tuple
#print axioms TupleSum.correct
#print axioms TupleSum.workShort
#print axioms TupleSum.constructionShort
#print axioms TupleSum.not_all_numbers
#print axioms TupleSum.not_a_tuple
#print axioms TupleSum.price_bound
#print axioms TupleSum.enters
#print axioms TupleSumWrong.skipsFirst_fails
#print axioms TupleSumWrong.pastEnd_fails
#print axioms TupleSumWrong.noStep_fails
#print axioms Sum.whole
#print axioms Gcd.whole
#print axioms Search.whole

run_cmd do
  let env ← getEnv
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  let mut count := 0
  for (name, info) in env.constants.toList do
    let some i := env.getModuleIdxFor? name | continue
    unless (`Proved).isPrefixOf env.header.moduleNames[i.toNat]! do continue
    if info matches .axiomInfo _ then throwError "added axiom {name}"
    let bad := (← collectAxioms name).filter (!allowed.contains ·)
    if !bad.isEmpty then throwError "{name} rests on {bad}"
    if (info matches .thmInfo _) && !name.isInternal then count := count + 1
  logInfo m!"axioms: {count} theorems, with those that Lean generates; none rests on more than {allowed}"

-- the document of each program reads as the program of the theorems
run_cmd do
  let lines ← IO.FS.lines "documents.jsonl"
  let same (line : String) (P : Program) : CommandElabM Unit := do
    match Decode.document line with
    | .error e => throwError e
    | .ok d => match d.start with
      | .error e => throwError e
      | .ok s =>
        unless (repr s.program).pretty == (repr P).pretty do throwError "the document {d.name} is another program:\n{repr s.program}"
        logInfo m!"document {d.name}: the program of the theorems"
  same lines[0]! Parity.program
  same lines[1]! TupleSum.program
