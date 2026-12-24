import Lean.Elab.Command
import Text
import LoomE3.Decode
/-
No `sorry`, no axiom beyond Lean's three. The four programs are those of their documents (texts/*.json), read by edition 3's reader;
its answer for each document is the outcome that the theorem speaks of. The statement once more, without the names of Real.lean. A
machine that meets no limit and one that does. And names that C would read otherwise are refused.
-/
open Lean Elab Command LoomE3 LoomText

example (M : Machine) (A : Assumed M) (o : Offer) (taken : M.taken Shared.text o) (done : M.exit Shared.text o = 0) :
    ∃ r, M.record Shared.text o = some r ∧
      Runs ⟨[], [⟨"d", 1, .plain (.prim ⟨"d", "x"⟩ .add
        (.letIn ⟨"d", "y"⟩ (.loc ⟨"d", "a"⟩ 0) (.prim ⟨"d", "b"⟩ .add (.loc ⟨"d", "c"⟩ 0) (.loc ⟨"d", "c"⟩ 0)))
        (.letIn ⟨"d", "y"⟩ (.loc ⟨"d", "a"⟩ 0) (.prim ⟨"d", "b"⟩ .add (.loc ⟨"d", "c"⟩ 0) (.loc ⟨"d", "c"⟩ 0))))⟩], 0⟩
        o.schedule o.input o.allowance r :=
  ⟨_, (Shared.right M A o ⟨⟨trivial, ⟨trivial, trivial, trivial⟩⟩, ⟨trivial, ⟨trivial, trivial, trivial⟩⟩, trivial⟩ taken).1 done, runs_iff.2 rfl⟩

/-- Not for want of a machine: on `strong` each accepted text ends with exit 0, for every offer that has the literals. -/
example (text : String) (p : Source) (ok : accepts text p = true) (o : Offer) (has : p.body.Has o.pool) :
    strong.exit text o = 0 ∧ strong.record text o = some (outcome (p.program o.pool) o.schedule o.input o.allowance) := by
  obtain ⟨t, ht, laid⟩ := accepts_iff ok
  have T : strong.Taken text o t := ⟨ht, ⟨p, laid⟩, trivial⟩
  have r := text_right text p ok strong (model_assumed _) o has trivial
  exact ⟨r.2 (strong_limit T), r.1 (r.2 (strong_limit T))⟩

run_cmd do
  let env ← getEnv
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  let mut count := 0
  for (name, info) in env.constants.toList do
    if (`LoomText).isPrefixOf name then
      if info matches .axiomInfo _ then throwError "added axiom {name}"
      let bad := (← collectAxioms name).filter (!allowed.contains ·)
      if !bad.isEmpty then throwError "{name} rests on {bad}"
      if (info matches .thmInfo _) && !name.isInternal then count := count + 1
  logInfo m!"axioms: {count} theorems, none on more than {allowed}"

def poolOf (l : List (String × Nat)) (s : String) : Option Value := (l.lookup s).map .nat

run_cmd do
  for (name, p, pool) in [("shelf", Shelf.source, [("two", 2)]), ("zero", Zero.source, [("v1", 1)]), ("shared", Shared.source, []),
      ("whole", Whole.source, [("one", 1)])] do
    let bytes ← IO.FS.readBinFile s!"texts/{name}.json"
    let .ok d := Decode.documentOfBytes bytes | throwError "{name}: the document can't be read"
    let .ok s := d.start | throwError "{name}: no start"
    unless d.grounds.isEmpty && (repr s.program).pretty == (repr (p.program (poolOf pool))).pretty do
      throwError "{name}: another program"
  logInfo "programs: the four are those of their documents"

/- Limits do occur in machines that have all the properties, in each of the three ways, and then the exit isn't 0. In the third
a whole record is there, and it isn't the program's: so the theorem must ask for exit 0. -/
run_cmd do
  let o : Offer := ⟨poolOf [("one", 1)], .nat 5, ⟨1000, 1000⟩, none⟩
  let right := outcome (Whole.source.program o.pool) o.schedule o.input o.allowance
  let same (r : Option Outcome) := (repr r).pretty == (repr (some right)).pretty
  let run (w : Weak) := (modelRun w Whole.text o, (model w).exit Whole.text o)
  let (s, e) := run ⟨none, false, false⟩
  unless e == 0 && same s.1.record do throwError "the strong machine"
  for (w, st, whole) in [(⟨some 3, true, false⟩, Status.incomplete, false), (⟨some 3, false, true⟩, .invalid, false), (⟨some 3, false, false⟩, .done, true)] do
    let (s, e) := run w
    unless e != 0 && s.1.limit && s.2 == st && s.1.record.isSome == whole && !same s.1.record do throwError "a weak machine"
  logInfo "limits: three machines with one, three ways to end, never with exit 0"

/- The layout's own text for a program whose names C reads as they are is accepted. With a name that has one of these signs C reads
something else, or the emitter writes the sign in octal, and it is refused. -/
run_cmd do
  let trial (n : String) : Bool :=
    let p : Source := ⟨[(n, 2)], "d", "x", .letIn n (.op n (.cas ⟨n, 2⟩ 1) (.cons (.loc "a" 0) .nil)) (.lit "b" n)⟩
    accepts (String.ofList (p.tree c!"00" .a3b [3]).print) p
  unless trial "a.b-c 7_" do throwError "a plain name is refused"
  for n in ["a\\", "a\"b", "a\",\"b", "a\nb", "a??/", "a/*", "ä", "a\tb", "a,b", "a{"] do
    if trial n then throwError "accepted with the name {n}"
  logInfo "names: ten that C would read otherwise, or the emitter writes otherwise, are refused"
