"""Produce the isolated Lean fault runner by exact source insertion; no proof modification."""
import sys,pathlib
src=pathlib.Path(sys.argv[1]).read_text()
a='def runValue (s : Decode.Start) (sel : Site × Nat) : Json := Id.run do\n let o := (newRun s.names s.program s.schedule s.input s.allowance).erase'
assert src.count(a)==1
fault=r'''def targetRow : Nat → Option Row
 | 1 => some .addNatural | 2 => some .subNatural | 3 => some .compareSameWidth | 4 => some .mulNatural
 | 5 => some .divmodZero | 6 => some .divmodShort | 7 => some .divmodFunded
 | 8 => some .shlZero | 9 => some .shlNatural | 10 => some .shrNatural
 | 11 => some .andNatural | 12 => some .xorWrongKind | _ => none

def alteredStep (mode : Nat) (D : Catalogue) (P : Program) (σ : Schedule) (c : NConfig Nat) : NNext Nat :=
 match nplan D P c.control c.stack with
 | .move c' k => .go ⟨c', k, c.bal, c.trace, c.names⟩
 | .pay s q ops e k =>
   let q' := if some q.row = targetRow mode then {q with work := q.work+1} else q
   npay newRule σ s q' ops e k c.bal c.trace c.names
 | .halt e => .stop ⟨e,c.bal,c.trace,c.names⟩

def faultRun (mode : Nat) (D : Catalogue) (P : Program) (σ : Schedule) : Nat → NConfig Nat → Option (NOutcome Nat)
 | 0, _ => none
 | fuel+1, c => match alteredStep mode D P σ c with
   | .stop o => some o
   | .go c' => faultRun mode D P σ fuel c'

def runValue (mode : Nat) (s : Decode.Start) (sel : Site × Nat) : Json := Id.run do
 let some no := faultRun mode s.names s.program s.schedule 100000 (nstart s.names 1 s.input s.allowance)
   | return obj [("end",arr [str "fuel-cap"])]
 let o := no.erase'''
src=src.replace(a,fault)
src=src.replace('def compact (line : ByteArray)', 'def compact (mode : Nat) (line : ByteArray)')
src=src.replace('runValue s d.selection','runValue mode s d.selection')
src=src.replace('let [file] := args | return 2','let [file] := args | return 2')
src=src.replace('IO.println ((compact (data.extract a i)).compress)','IO.println ((arr ((List.range 13).map fun m => compact m (data.extract a i))).compress)')
src=src.replace('IO.println ((compact (data.extract a data.size)).compress)','IO.println ((arr ((List.range 13).map fun m => compact m (data.extract a data.size))).compress)')
pathlib.Path(sys.argv[2]).write_text(src)
