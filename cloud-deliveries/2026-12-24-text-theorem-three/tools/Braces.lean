import Text.Source
import Text.Assumed
/- The same scripts through `Machine.line`. usage: lake env lean --run Braces.lean TEXT < SCRIPTS (in lean/) -/
open LoomText
structure St where
  script : List Char
  log : String
  fault : Bool
  short : Bool
def St.next (s : St) : Nat × St := match s.script with
  | c :: r => (c.toNat - 48, { s with script := r })
  | [] => (1, s)
def St.say (s : St) (f : String) (i : Nat) : St × Bool :=
  let (a, s) := s.next
  ({ s with log := s.log ++ s!"{f} {i};", fault := s.fault || a == 2, short := s.short || a == 3 }, a == 1)
def talker : Machine where
  State := St
  view s := ⟨fun _ => none, none, ⟨0, 0⟩, [], none, none, s.fault, s.short, false, false⟩
  taken _ _ := True
  atRoot _ _ := ⟨[], "", false, false⟩
  call _ _ c s := match c with
    | .step i => s.say "step" i | .bind i => s.say "bind" i | .enter i => s.say "enter" i | .move i => s.say "move" i
    | .release i => s.say "release" i | .clean i => s.say "clean" i | .project => s.say "project" 0
    | .releaseResult => s.say "release" 999999 | .cleanResult => s.say "clean" 999999
  select _ _ i s := let (a, s) := s.next; ({ s with log := s.log ++ s!"select {i};" }, if a = 0 then none else some (a - 1))
  abandon _ _ s := { s with log := s.log ++ "abandon;" }
  run _ _ := (⟨[], "", false, false⟩, .invalid)
  exit _ _ := 0
partial def go (o : Offer) (stop l : List Stmt) (s : St) : String :=
  match talker.line "" o stop l s with
  | some (.on l s) => go o stop l s
  | some (.back s st) => s.log ++ (match st with | .done => "done" | .invalid => "invalid" | .incomplete => "incomplete")
  | none => "NO LINE"
partial def loop (o : Offer) (t : CText) (h : IO.FS.Stream) : IO Unit := do
  let l ← h.getLine
  if l.isEmpty then return
  IO.println (go o (behind t.body) t.body ⟨l.trimAscii.toString.toList, "", false, false⟩); loop o t h
def main (a : List String) : IO Unit := do
  let some t := LoomText.read (← IO.FS.readFile a.head!) | throw (.userError "not read")
  loop ⟨fun _ => none, .empty, ⟨0, 0⟩, none⟩ t (← IO.getStdin)
