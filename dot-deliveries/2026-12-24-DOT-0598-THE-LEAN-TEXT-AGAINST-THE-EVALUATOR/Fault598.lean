import LoomE4.Decode
import LoomE4.Names.Run
open Lean LoomE4 LoomE4.Names

def arr (xs : List Json) : Json := .arr xs.toArray
def obj (xs : List (String × Json)) : Json := Json.mkObj xs
def nat (n : Nat) : Json := toJson n
def str : String → Json := Json.str
def pair (p : Pair) : Json := arr [nat p.W,nat p.C]
partial def valText : Value → String
 | .nat n => toString n
 | .tuple vs => "⟨" ++ String.intercalate "," (vs.map valText) ++ "⟩"
 | .case c j v => c.name ++ "." ++ toString j ++ "(" ++ valText v ++ ")"
def value : Value → Json
 | .nat n => nat n
 | v => str (valText v)
def site (s : Site) (v : Nat) : Json := arr [str s.definition,str s.occurrence,nat v]
def afterName : After → String
 | .beforeQuote => "before-quote" | .hold => "hold" | .commit => "commit"
def endValue (p : Program) : End → Json
 | .returned v => arr [str "return",value v]
 | .failed f vs => arr [str "failure",str ((p.defs[f]?.map Def.name).getD ""),arr (vs.map value)]
 | .cut r => arr [str "cut",str (if r.axis = .work then "work" else "construction"),site r.site r.visit]
 | .interrupted i out => arr [str "interrupt",str i.cause,site i.site i.visit,str (afterName i.after),pair out]
 | .malformed => arr [str "malformed"]
def targetRow : Nat → Option Row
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
 let o := no.erase
 let events := o.trace.reverse
 let mut b := s.allowance
 let mut purchased := (⟨0,0⟩ : Pair)
 let mut selected := none
 let mut ledger := #[]
 for e in events do
   let q : Pair := ⟨e.work,e.cons⟩
   b := ⟨b.W-q.W,b.C-q.C⟩
   purchased := ⟨purchased.W+q.W,purchased.C+q.C⟩
   ledger := ledger.push (arr [site e.site e.visit,pair q])
   if e.site == sel.1 && e.visit == sel.2 then selected := some (pair q,pair b)
 let sample := selected.getD (pair ⟨0,0⟩,pair o.bal)
 return obj [("end",endValue s.program o.result),("paid",pair purchased),
   ("balance",pair o.bal),("ledger",.arr ledger),("linked",arr [sample.1,sample.2]),("account",toJson (b == o.bal))]
def decline (g : List String) : Json := match g with
 | [cause] => obj [("end",arr [str "preentry",str cause])]
 | _ => obj [("end",arr [str "refused"])]
def compact (mode : Nat) (line : ByteArray) : Json :=
 match Decode.documentOfBytes line with
 | .error _ => obj [("ordinary",decline []),("linked-exact",decline [])]
 | .ok d =>
   let noOrd := decline d.grounds
   let noLink := decline (d.grounds ++ d.linkedGrounds)
   let r := if d.grounds.isEmpty then match d.start with
     | .error _ => decline []
     | .ok s => runValue mode s d.selection
    else noOrd
   obj [("ordinary",r),("linked-exact",if d.linkedGrounds.isEmpty then r else noLink)]
def main (args : List String) : IO UInt32 := do
 let [file] := args | return 2
 let data ← IO.FS.readBinFile file
 let mut a := 0
 for i in [0:data.size] do
   if data[i]! == 10 then
     if i > a then IO.println ((arr ((List.range 13).map fun m => compact m (data.extract a i))).compress)
     a := i+1
 if a < data.size then IO.println ((arr ((List.range 13).map fun m => compact m (data.extract a data.size))).compress)
 return 0
